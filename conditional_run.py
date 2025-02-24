import os
import re
import shutil
import subprocess
import logging
import json
from datetime import datetime,timedelta

# Define the epoch (starting point) for the custom system
EPOCH = datetime(1900, 1, 1)

def gregorian_to_custom(gregorian_dt):
    """
    Convert a Gregorian datetime to the custom datetime system.
    
    :param gregorian_dt: A datetime object or a string in format 'YYYYMMDDHH'
    :return: A tuple of (days, hours) in the custom system
    """
    if isinstance(gregorian_dt, str):
        gregorian_dt = datetime.strptime(gregorian_dt, '%Y%m%d%H')
    
    delta = gregorian_dt - EPOCH
    total_hours = int(delta.total_seconds() / 3600)
    days = total_hours // 24
    hours = total_hours % 24
    
    return days, hours

def custom_to_gregorian(days, hours=0):
    """
    Convert a custom datetime (days and hours) to a Gregorian datetime.
    
    :param days: Number of days in the custom system
    :param hours: Number of hours in the custom system (default 0)
    :return: A datetime object
    """
    total_hours = days * 24 + hours
    return EPOCH + timedelta(hours=total_hours)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename="debug_ensemble_run.log", 
    datefmt='%Y-%m-%d %H:%M:%S'
)

def extract_timeseries(file_path):
    # Dummy extraction implementation.
    logging.debug(f"Extracting timeseries from {file_path}")
    return 1, [{"name": "ts_out", "type": "dummy", "interval": 1, "num_points": 10, "data": [("dummy", "date")]}]

def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    logging.debug(f"Recreating file with time limits from {start_datetime} to {end_datetime}")
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")
        for ts in timeseries:
            outfile.write(f"  {ts['name']} {ts['type']} {ts['interval']} {ts['num_points']}\n")
    logging.debug(f"File with time limits saved to {output_file_path}")

def increment_julian_days(input_file, output_file, days_to_add):
    logging.debug(f"Incrementing Julian days by {days_to_add} from {input_file} to {output_file}")
    with open(input_file, 'r') as file:
        content = file.read()
    pattern = r'(julian\w*Day\w*=)(\d+)'
    def increment_day(match):
        var_name, day = match.groups()
        new_day = int(day) + days_to_add
        return f"{var_name}{new_day}"
    updated_content = re.sub(pattern, increment_day, content)
    with open(output_file, 'w') as file:
        file.write(updated_content)
    logging.debug("Julian days incremented.")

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
    except Exception as e:
        logging.error(f"Error copying {src} to {dst}: {e}")
def extract_julianDays(file_path):
    """
    Extracts and returns the julianDayForStartOfRun and julianDayForEndOfRun
    from the given arguments file as a tuple (start, end).

    Parameters:
        file_path (str): Path to the arguments file.

    Returns:
        tuple: (julianDayForStartOfRun, julianDayForEndOfRun) as integers.
                Returns (None, None) if either key is not found or correct parsing fails.
    """
    start_day = None
    end_day = None

    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                if key == "julianDayForStartOfRun":
                    try:
                        start_day = int(value)
                    except ValueError:
                        start_day = value
                elif key == "julianDayForEndOfRun":
                    try:
                        end_day = int(value)
                    except ValueError:
                        end_day = value

    return (start_day, end_day)
        
        # Example usage:
        # file_path = "./resj/testData/LRI2res_sequential/arguments.txt"
        # start, end = extract_julianDays(file_path)
        # print("julianDayForStartOfRun =", start)
        # print("julianDayForEndOfRun =", end)        
def update_arguments_file(file_path, old_base, new_base,new_text):
    """
    Updates the file paths in the given arguments file by replacing occurrences of old_base with new_base.
    
    Parameters:
      file_path (str): Path to the arguments.txt file.
      old_base (str): The file path portion to replace.
      new_base (str): The new file path portion.
    """
    
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        updated_content = content.replace(old_base, new_text)

        logging.debug(f"Arguments file '{file_path}' updated: replaced '{old_base}' with '{new_base}'.")
        return updated_content
    except Exception as e:
        logging.error(f"Failed to update arguments file '{file_path}': {e}")

def ensemble_run(basin):
    logging.debug("Starting ensemble_run for ensemble forecasts")
    # Folder that contains the base simulation files (e.g., original_arguments.txt, ts_original.txt, etc.)
    # base_sim_folder = './ensemble_base'
    base_sim_folder = f'./testData/{basin}_ensemble_base/'
    # Archive folder for all ensemble runs
    archive_folder = f'./archive_{basin}_ensemble'
    os.makedirs(archive_folder, exist_ok=True)
    
    # Number of ensemble runs to perform
    num_ensembles = 40
    
    for i in range(num_ensembles):
        ensemble_folder = os.path.join(archive_folder, f'ensemble_{i}')
        logging.info(f"Creating ensemble folder: {ensemble_folder}")
        # Copy the entire base simulation folder into the ensemble folder
        try:
            shutil.copytree(base_sim_folder, ensemble_folder)
        except Exception as e:
            logging.error(f"Error copying base folder to {ensemble_folder}: {e}")
            continue
        
        # Copy the resj executable into the ensemble folder
        resj_src = './bin/resj'
        resj_dst = os.path.join(ensemble_folder, 'resj')
        try:
            shutil.copy(resj_src, resj_dst)
            os.chmod(resj_dst, 0o755)
            logging.debug(f"Copied resj executable to {resj_dst}")
        except Exception as e:
            logging.error(f"Error copying resj executable to {ensemble_folder}: {e}")
            continue
        

 
        # Here you could call your update_arguments_file function if required.
        # After copying the source folder, update the arguments file within the evaluation folder.
        arguments_file = os.path.join(ensemble_folder, 'arguments.txt')
        old_path = "$"  
        new_path = ensemble_folder  # add trailing slash if needed
        new_text =  "./"  # add trailing slash if needed
        updated_content = update_arguments_file(arguments_file, old_path, new_path, new_text)
        with open(os.path.join(new_path, 'arguments.txt'), 'w') as f:
            f.write(updated_content)        
        # Execute the simulation in this ensemble folder.
        logging.debug(f"Starting external process resj in {ensemble_folder} ...")

        original_statesI_data = read_statesI(statesI_file_original)
        compare_and_update_states(statesI_file, statesO_file, statesI_file)
        logging.info(f"Modified statesI.txt for iteration {i+1}")

        write_to_csv(csv_output_file, statesI_file, i+1)
        logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")
        try:
            result = subprocess.run([f'./resj', './arguments.txt'],
                                    cwd=ensemble_folder,
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE,
                                    check=True)
            logging.info(f"Ensemble run iteration {i} completed successfully.")
            logging.debug(f"Process stdout: {result.stdout.decode().strip()}")
        except subprocess.CalledProcessError as e:
            logging.error(f"Ensemble run iteration {i} failed: {e.stderr.decode().strip()}")
            

def conditional_run():
    logging.debug("Starting conditional_run")
    input_ts_file_path = './ts_original.txt'
    output_ts_file_path = './output.txt'
    input_args_file = './original_arguments.txt'
    output_args_file = './arguments.txt'
    archive_folder = './archive_conditional'
    
    os.makedirs(archive_folder, exist_ok=True)
    
    start_datetime = "2008040600"
    end_datetime = "2008041100"
    horizon_days = 7
    # unique_id = uuid.uuid4().hex
    # eval_folder = os.path.join(archive_folder, f'eval_{multiprocessing.current_process().name}_{unique_id}')
 
    # Recreate file with time limits
    recreate_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime, end_datetime)
    
    num_timeseries, timeseries = extract_timeseries(input_ts_file_path)
    # Number of ensemble runs to perform
    num_ensembles = 40
    
    for i in range(num_ensembles):
        ensemble_folder = os.path.join(archive_folder, f'ensemble_{i}')
        # logging.info(f"Conditional Run Iteration {i+1}/{max_iterations}")
        days_to_add = 0  # In this mode, days_to_add is fixed.
        
        increment_julian_days(input_args_file, output_args_file, days_to_add)
        recreate_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime, end_datetime)
                # After copying the source folder, update the arguments file within the evaluation folder.
        arguments_file = os.path.join(ensemble_folder, 'arguments.txt')
        old_path = "$"  
        new_path = ensemble_folder  # add trailing slash if needed
        new_text =  "./"  # add trailing slash if needed
        updated_content = update_arguments_file(arguments_file, old_path, new_path, new_text)
        with open(os.path.join(new_path, 'arguments.txt'), 'w') as f:
            f.write(updated_content)
        # process = subprocess.Popen(['./bin/resj', output_args_file],
        #                            stdout=subprocess.PIPE,
        #                            stderr=subprocess.PIPE)
        if i == 0:
            statesI_file_original = base_folder + 'statesI_original.txt'
            statesI_file = base_folder + 'statesI.txt'
            statesO_file = base_folder + 'statesO.txt'
            # output_ts_file_path = base_folder + 'output.txt'
            # csv_output_file = base_folder + 'modified_data.csv'
        else:
            prev_run_folder = os.path.join(archive_folder, f'run_{i}/')
            statesI_file_original = prev_run_folder + 'statesI_original.txt'
            statesI_file = prev_run_folder + 'statesI.txt'
            statesO_file = prev_run_folder + 'statesO.txt'
            # output_ts_file_path = prev_run_folder + 'output.txt'
            # csv_output_file = base_folder + 'modified_data.csv'

            original_statesI_data = read_statesI(statesI_file_original)
            compare_and_update_states(statesI_file, statesO_file, statesI_file)
            logging.info(f"Modified statesI.txt for iteration {i+1}")

            # write_to_csv(csv_output_file, statesI_file, i+1)
            # logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")        
        process = subprocess.Popen(['./resj', './arguments.txt'], 
                                cwd=ensemble_folder, 
                                stdout=subprocess.PIPE, 
                                stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        if process.returncode == 0:
            logging.info(f"Process for conditional run iteration {i+1} completed successfully")
            safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
        else:
            logging.error(f"Process failed in conditional run iteration {i+1}")
    logging.info("Conditional run completed.")

# if __name__ == "__main__":
#     conditional_run()
if __name__ == "__main__":
    basin = 'mmdn6grl'
    basin = 'LRI2res'
    base_folder = f'./testData/{basin}_ensemble_base/'
    archive_folder = f'./archive_{basin}_sequential'
    statesI_file_original = base_folder + 'tatesI_original.txt'
    statesI_file = base_folder + 'statesI.txt'
    statesO_file = base_folder + 'statesO.txt'
    output_ts_file_path = base_folder + 'output.txt'
    csv_output_file = base_folder + 'modified_data.csv'
    # You could choose to run conditional_run() or ensemble_run() here.
    # For ensemble forecasts analysis, call:
    ensemble_run(basin)