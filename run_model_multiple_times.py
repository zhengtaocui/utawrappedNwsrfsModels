import subprocess
import os
import shutil
import random
import math
import csv
import re
from collections import defaultdict
from datetime import datetime, timedelta
import json
from platypus import NSGAII, Problem, Real
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt='%Y-%m-%d %H:%M:%S',
    filename="debug.log",       # logs will be saved to debug.log in the current directory
    filemode="w"                # overwrite the file each time; use "a" to append
)

def generate_params_file(template_path, output_path, variables):
    logging.debug(f"Generating params file from template {template_path} to {output_path}")
    with open(template_path, 'r') as template_file:
        template_content = template_file.read()

    # Replace placeholders with actual values
    for i, value in enumerate(variables, start=1):
        placeholder = f'{{var{i}}}'
        template_content = template_content.replace(placeholder, str(value))
        logging.debug(f"Replacing {placeholder} with {value}")

    # Write the new content to the output file
    with open(output_path, 'w') as output_file:
        output_file.write(template_content)
    logging.debug("Params file generated.")

def read_performance_metrics(file_path):
    logging.debug(f"Reading performance metrics from {file_path}")
    metrics = {}
    with open(file_path, 'r') as file:
        for line in file:
            if ':' in line:
                key, value = line.split(':')
                metrics[key.strip()] = float(value.strip())
                logging.debug(f"Read {key.strip()} = {value.strip()}")
    return metrics

def extract_timeseries(file_path):
    logging.debug(f"Extracting timeseries from {file_path}")
    with open(file_path, 'r') as file:
        content = file.read()

    num_timeseries = int(content.strip().split('\n')[0])
    header_pattern = re.compile(r'^\s*(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s*$')
    data_pattern = re.compile(r'^\s*(-?\d+\.?\d*)\s+(\d+)\s*$')
    timeseries = []
    current_series = None

    for line in content.strip().split('\n')[1:]:
        header_match = header_pattern.match(line)
        if header_match:
            if current_series:
                timeseries.append(current_series)
            name, type_, interval, num_points, measurement, unit = header_match.groups()
            logging.debug(f"Header found: {name}, {type_}, {interval}, {num_points}, {measurement}, {unit}")
            current_series = {
                'name': name,
                'type': type_,
                'interval': int(interval),
                'num_points': int(num_points),
                'measurement': measurement,
                'unit': unit,
                'data': []
            }
        else:
            data_match = data_pattern.match(line)
            if data_match and current_series:
                value, date_time = data_match.groups()
                current_series['data'].append((float(value), date_time))
                logging.debug(f"Data point added: {value}, {date_time}")

    if current_series:
        timeseries.append(current_series)
    logging.debug(f"Extracted {num_timeseries} timeseries.")
    return num_timeseries, timeseries

def extract_output_timeseries(file_path):
    logging.debug(f"Extracting output timeseries from {file_path}")
    with open(file_path, 'r') as file:
        content = file.read()

    header_pattern = re.compile(r'^\s*(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$')
    data_pattern = re.compile(r'^\s*(-?\d+\.?\d*)\s+(\d+)\s*$')
    timeseries = []
    current_series = None

    for line in content.strip().split('\n'):
        header_match = header_pattern.match(line)
        if header_match:
            if current_series:
                timeseries.append(current_series)
            name, type_, interval, start_date, num_points = header_match.groups()
            logging.debug(f"Output header found: {name}, {type_}, {interval}, {start_date}, {num_points}")
            current_series = {
                'name': name,
                'type': type_,
                'interval': int(interval),
                'start_date': start_date,
                'num_points': int(num_points),
                'data': []
            }
        else:
            data_match = data_pattern.match(line)
            if data_match and current_series:
                value, date_time = data_match.groups()
                current_series['data'].append((float(value), date_time))
                logging.debug(f"Output data added: {value}, {date_time}")

    if current_series:
        timeseries.append(current_series)
    logging.debug(f"Extracted {len(timeseries)} output timeseries.")
    return len(timeseries), timeseries

def increment_julian_days(input_file, output_file, days_to_add):
    logging.debug(f"Incrementing Julian days by {days_to_add} from {input_file} to {output_file}")
    with open(input_file, 'r') as file:
        content = file.read()

    pattern = r'(julian\w*Day\w*=)(\d+)'
    def increment_day(match):
        var_name, day = match.groups()
        new_day = int(day) + days_to_add
        logging.debug(f"Incrementing {var_name} from {day} to {new_day}")
        return f"{var_name}{new_day}"

    updated_content = re.sub(pattern, increment_day, content)

    with open(output_file, 'w') as file:
        file.write(updated_content)
    logging.debug("Julian days incremented.")

def read_statesI(file_path):
    logging.debug(f"Reading states from {file_path}")
    data = {}
    with open(file_path, 'r') as file:
        for line in file:
            key, value = line.strip().split('=')
            try:
                data[key] = float(value)
            except ValueError:
                data[key] = value
            logging.debug(f"State {key} = {data[key]}")
    return data

def write_statesI(file_path, data):
    logging.debug(f"Writing states to {file_path}")
    with open(file_path, 'w') as file:
        for key, value in data.items():
            if isinstance(value, float):
                file.write(f"{key}={value:.6f}\n")
            else:
                file.write(f"{key}={value}\n")
    logging.debug("States file written.")

def vary_float_values(data):
    logging.debug("Varying float values in states data...")
    for key, value in data.items():
        if isinstance(value, float):
            if 'BLENDTS' not in key.split('_') and 'BLENDTBL' not in key.split('_'):
                variation_factor = random.uniform(0.92, 1.10)
                variation_ADD = 5 * random.uniform(0.92, 1.10)
                new_value = round(value * variation_factor + variation_ADD, 6)
                logging.debug(f"Varying {key}: from {value} to {new_value}")
                data[key] = new_value
            else:
                data[key] = int(value)
        else:
            data[key] = value  
    return data

def compare_and_update_states(statesI_path, statesO_path, new_statesI_path):
    logging.debug(f"Comparing and updating states from {statesI_path} with {statesO_path}")
    def read_states_file(file_path):
        data = {}
        with open(file_path, 'r') as file:
            for line in file:
                key, value = line.strip().split('=')
                data[key] = [value, type(value)]
                logging.debug(f"Read {key} = {value} ({type(value)})")
        return data

    def write_value(data, key):
        if data[key][1] == int:
            return int(data[key][0])
        elif data[key][1] == float:
            return str(float(data[key][0]))
        elif data[key][1] == str:
            return str(data[key][0])

    statesI = read_states_file(statesI_path)
    statesO = read_states_file(statesO_path)
    for key in statesI.keys():
        if key in statesO:
            statesI[key] = statesO[key]
            logging.debug(f"Updating {key} to {statesO[key]}")
    with open(new_statesI_path, 'w') as file:
        for key, value in statesI.items():
            file.write(f"{key}={write_value(statesI, key)}\n")
    logging.debug(f"New states file created: {new_statesI_path}")

def write_to_csv(file_path, data, iteration):
    logging.debug(f"Writing iteration {iteration} data to CSV file {file_path}")
    file_exists = os.path.isfile(file_path)
    with open(file_path, 'a', newline='') as csvfile:
        fieldnames = ['iteration'] + list(data.keys())
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        row_data = {'iteration': iteration}
        row_data.update(data)
        writer.writerow(row_data)
    logging.debug("CSV file updated.")

def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    logging.debug(f"Recreating file with time limits from {start_datetime} to {end_datetime}")
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    start_dt = datetime.strptime(start_datetime, "%Y%m%d%H")
    end_dt = datetime.strptime(end_datetime, "%Y%m%d%H")

    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")
        for ts in timeseries:
            filtered_data = [
                (value, date_time) for value, date_time in ts['data']
                if start_dt <= datetime.strptime(date_time, "%Y%m%d%H") <= end_dt
            ]
            if filtered_data:
                outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {len(filtered_data)} {ts['measurement']} {ts['unit']}\n")
                for value, date_time in filtered_data:
                    outfile.write(f"{value:.6f} {date_time}\n")
    logging.debug(f"File with time limits saved to {output_file_path}")

def recreate_file_with_reverse_cumulative(input_file_path, output_file_path, horizon_days):
    logging.debug(f"Recreating file with reverse cumulative values (horizon days={horizon_days})")
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    transformed_timeseries = transform_to_reverse_cumulative(timeseries, horizon_days)
    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")
        for ts in transformed_timeseries:
            outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {ts['num_points']} {ts['measurement']} {ts['unit']}\n")
            for value, date_time in ts['data']:
                outfile.write(f"{value:.6f} {date_time}\n")
    logging.debug(f"Reverse cumulative file saved to {output_file_path}")

def transform_to_reverse_cumulative(timeseries, horizon_days):
    logging.debug("Transforming timeseries to reverse cumulative format")
    def parse_datetime(date_str):
        return datetime.strptime(date_str, "%Y%m%d%H")
    def format_datetime(dt):
        return dt.strftime("%Y%m%d%H")
    transformed_timeseries = []
    for ts in timeseries:
        daily_data = defaultdict(list)
        for value, date_time in ts['data']:
            day = parse_datetime(date_time).date()
            daily_data[day].append((value, date_time))
        sorted_days = sorted(daily_data.keys())
        transformed_data = []
        for i, day in enumerate(sorted_days):
            future_days = sorted_days[i:i+horizon_days]
            reverse_cumulative = sum(
                value
                for future_day in future_days
                for value, _ in daily_data[future_day]
            )
            transformed_data.append((reverse_cumulative, daily_data[day][0][1]))
        transformed_ts = ts.copy()
        transformed_ts['data'] = transformed_data
        transformed_ts['num_points'] = len(transformed_data)
        transformed_timeseries.append(transformed_ts)
    logging.debug("Transformation to reverse cumulative completed")
    return transformed_timeseries

def safe_copy(src, dst):
    try:
        shutil.copy2(src, dst)
        logging.debug(f"Successfully copied {src} to {dst}")
    except FileNotFoundError:
        logging.warning(f"{src} not found. Skipping copy operation.")
    except PermissionError:
        logging.error(f"Permission denied while copying {src} to {dst}.")
    except Exception as e:
        logging.error(f"Unexpected error while copying {src} to {dst}: {e}")

#-----------------------------------------------------------
# 1. Sensetivity Analysis
def sensetivity_analysis(max_iterations):
    logging.debug("Starting sensetivity_analysis")
    output_ts_dict = {}
    for i in range(max_iterations):
        logging.info(f"Iteration {i+1}/{max_iterations}")

        original_statesI_data = read_statesI(statesI_file_original)
        modified_statesI_data = vary_float_values(original_statesI_data)
        for m, n in modified_statesI_data.items():
            logging.debug(f"Modified state - {m}: {n}")
            
        write_statesI(statesI_file, modified_statesI_data)
        logging.info(f"Modified statesI.txt for iteration {i+1}")
        
        write_to_csv(csv_output_file, modified_statesI_data, i+1)
        logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")

        process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        logging.debug(f"Process return code: {process.returncode}")
        logging.debug(f"Process stdout: {stdout.decode().strip()}")
        logging.debug(f"Process stderr: {stderr.decode().strip()}")

        if process.returncode == 0:
            logging.info(f"Process for iteration {i+1} completed successfully")
            num_timeseries, timeseries = extract_output_timeseries(output_ts_file_path)
            temp_dict = {}
            for ts in timeseries:
                key = f"{ts['name']}_{ts['type']}"
                temp_dict[key] = {
                    "Start Date": ts.get('start_date', ''),
                    "First data point": str(ts['data'][:1]),
                    "Last data point": str(ts['data'][-1:]),
                    "Number of Points": ts['num_points'],
                    "Interval": ts['interval']
                }
            output_ts_dict[str(i)] = temp_dict
           
            safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
            safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
            safe_copy(statesO_file, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
            
            output_ts_file = os.path.join(archive_folder, output_timeseries_summary)
            with open(output_ts_file, 'w') as f:
                json.dump(output_ts_dict, f, indent=2)
            logging.info(f"Output timeseries summary written to {output_ts_file}")
        else:
            logging.error(f"Process failed in iteration {i+1}")
    logging.info("All sensetivity_analysis iterations completed.")

#-----------------------------------------------------------
# 2. Sequential Run
def sequential_run(number_of_intervals, days_interval):
    logging.debug("Starting sequential_run")
    start_datetime = "2008040600"
    end_datetime = "2008041100"

    num_timeseries, timeseries = extract_timeseries(input_ts_file_path)
    if timeseries[0].get('start_datetime','') and timeseries[-1].get('end_datetime',''):
        if start_datetime < timeseries[0]['start_datetime'] or end_datetime > timeseries[-1]['end_datetime']:
            logging.warning("Simulation dates are outside input timeseries range. Skipping simulation.")
            return

    output_ts_dict = {}
    for i in range(number_of_intervals):
        logging.info(f"Sequential Run Iteration {i+1}/{number_of_intervals}")
        days_to_add = (i+1)*days_interval

        increment_julian_days(input_args_file, resj_argument, days_to_add)
        recreate_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime, end_datetime)

        original_statesI_data = read_statesI(statesI_file_original)
        compare_and_update_states(statesI_file, statesO_file, statesI_file)
        logging.info(f"Modified statesI.txt for iteration {i+1}")

        write_to_csv(csv_output_file, statesI_file, i+1)
        logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")

        process = subprocess.Popen(['./resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        logging.debug(f"Process return code: {process.returncode}")

        if process.returncode == 0:
            logging.info(f"Process for sequential run iteration {i+1} completed successfully")
            temp_dict = {}
            for ts in timeseries:
                key = f"{ts['name']}_{ts['type']}"
                temp_dict[key] = {
                    "Start Date": ts.get('start_date',''),
                    "First data point": str(ts['data'][:1]),
                    "Last data point": str(ts['data'][-1:]),
                    "Number of Points": ts['num_points'],
                    "Interval": ts['interval']
                }
            output_ts_dict[str(i)] = temp_dict
            safe_copy(output_args_file, os.path.join(archive_folder, f'arguments_{i+1}.txt'))
            safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
            safe_copy(model_input_ts_file_path, os.path.join(archive_folder, f'ts_{i+1}.txt'))
            safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
            safe_copy(statesO_file, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
            output_ts_file = os.path.join(archive_folder, output_timeseries_summary)
            with open(output_ts_file, 'w') as f:
                json.dump(output_ts_dict, f, indent=2)
            logging.info(f"Output timeseries summary written to {output_ts_file}")
        else:
            logging.error(f"Process failed in sequential run iteration {i+1}")
    logging.info("Sequential run completed.")

#-----------------------------------------------------------
# 3. Conditional Run
def conditional_run():
    logging.debug("Starting conditional_run")
    num_timeseries, timeseries = extract_timeseries(input_ts_file_path)
    start_datetime = "2008040600"
    end_datetime = "2008041100"
    output_cummulative_ts_file_path = r'./testData/mmdn6grl/ts_reverse_cumulative.txt'
    horizon_days = 7
    recreate_file_with_reverse_cumulative(input_ts_file_path, output_cummulative_ts_file_path, horizon_days)
    
    output_ts_dict = {}
    for i in range(max_iterations):
        logging.info(f"Conditional Run Iteration {i+1}/{max_iterations}")
        days_to_add = 0  # Modify if needed

        increment_julian_days(input_args_file, resj_argument, days_to_add)
        recreate_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime, end_datetime)
        original_statesI_data = read_statesI(statesI_file_original)
        compare_and_update_states(statesI_file, statesO_file, statesI_file)
        logging.info(f"Modified statesI.txt for iteration {i+1}")

        write_to_csv(csv_output_file, statesI_file, i+1)
        logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")

        process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        logging.debug(f"Conditional run process return code: {process.returncode}")

        if process.returncode == 0:
            logging.info(f"Process for conditional run iteration {i+1} completed successfully")
            temp_dict = {}
            for ts in timeseries:
                key = f"{ts['name']}_{ts['type']}"
                temp_dict[key] = {
                    "Start Date": ts.get('start_date',''),
                    "First data point": str(ts['data'][:1]),
                    "Last data point": str(ts['data'][-1:]),
                    "Number of Points": ts['num_points'],
                    "Interval": ts['interval']
                }
            output_ts_dict[str(i)] = temp_dict
            safe_copy(output_args_file, os.path.join(archive_folder, f'arguments_{i+1}.txt'))
            safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
            safe_copy(model_input_ts_file_path, os.path.join(archive_folder, f'ts_{i+1}.txt'))
            safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
            safe_copy(statesO_file, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
            output_ts_file = os.path.join(archive_folder, output_timeseries_summary)
            with open(output_ts_file, 'w') as f:
                json.dump(output_ts_dict, f, indent=2)
            logging.info(f"Output timeseries summary written to {output_ts_file}")
        else:
            logging.error(f"Process failed in conditional run iteration {i+1}")
    logging.info("Conditional run completed.")

#-----------------------------------------------------------
# 4. MOEA Analysis
def MOEA_analysis(max_iterations):
    logging.debug("Starting MOEA_analysis")
    def evaluate(vars):
        logging.debug(f"Evaluating candidate solution with variables: {vars}")
        template_path = params_template_path
        output_path = params_output_path
        generate_params_file(template_path, output_path, vars)
        process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        logging.debug(f"MOEA process return code: {process.returncode}")
        if process.returncode == 0:
            metrics = read_performance_metrics(performance_summary_file_path)
            objective1 = metrics.get('Root Mean Square Error (RMSE)', float('inf'))
            objective2 = metrics.get('Max', float('inf'))
            objective3 = metrics.get('Min', float('inf'))
            logging.debug(f"MOEA objectives: RMSE={objective1}, Max={objective2}, Min={objective3}")
            return [objective1, objective2, objective3]
        else:
            logging.error("External process failed during MOEA evaluation, returning infinite objectives.")
            return [float('inf'), float('inf'), float('inf')]

    num_vars = 52
    problem = Problem(num_vars, 3)
    problem.types[:] = Real(0.1, 1.0)
    problem.function = evaluate
    algorithm = NSGAII(problem)
    algorithm.run(max_iterations)
    output_ts_dict = {}
    for i, solution in enumerate(algorithm.result):
        logging.info(f"\nMOEA Iteration {i+1}/{max_iterations}")
        logging.info(f"Objectives: {solution.objectives}")
        logging.info(f"Variables: {solution.variables}")
        modified_statesI_data = read_statesI(statesI_file)
        for j, key in enumerate(modified_statesI_data.keys()):
            if isinstance(modified_statesI_data[key], float):
                modified_statesI_data[key] = solution.variables[j]
        write_statesI(statesI_file, modified_statesI_data)
        write_to_csv(csv_output_file, modified_statesI_data, i+1)
        safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
        safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
        safe_copy(statesO_file, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
        output_ts_file = os.path.join(archive_folder, output_timeseries_summary)
        with open(output_ts_file, 'w') as f:
            json.dump(output_ts_dict, f, indent=2)
        logging.info(f"MOEA Output timeseries summary written to {output_ts_file}")
    logging.info("MOEA_analysis completed.")

if __name__ == "__main__":
    logging.debug("Starting main routine.")
    archive_folder = './archive'
    folder = r'./testData/mmdn6grl/'
    os.makedirs(archive_folder, exist_ok=True)
    logging.debug(f"Archive folder set at {archive_folder}")
        
    resj_argument = folder + 'arguments.txt'
    input_args_file = folder + 'original_arguments.txt'
    output_args_file = folder + 'arguments.txt'
    statesI_file_original = folder + 'tatesI_original.txt'
    statesI_file = folder + 'statesI.txt'
    statesO_file = folder + 'statesO.txt'
    output_ts_file_path = folder + 'output.txt'
    input_ts_file_path = folder + 'ts_original.txt'
    model_input_ts_file_path = folder + 'ts.txt'
    output_timeseries_summary = folder + 'output_timeseries_summary.txt'
    csv_output_file = folder + 'modified_data.csv'
    performance_summary_file_path = '/PerformanceMetrics.txt'
    params_template_path = folder + 'params_template.txt'
    params_output_path = folder + 'params.txt'
    max_iterations = 10

    # 1. Sensetivity Analysis
    sensetivity_analysis(max_iterations)

    # 2. Sequential Run
    number_of_intervals = 2
    days_interval = 2
    sequential_run(number_of_intervals, days_interval)

    # 3. Conditional Run
    conditional_run()

    # 4. MOEA Analysis (currently commented out)
    # MOEA_analysis(max_iterations)

    logging.debug("Main routine finished.")