import os
import re
import shutil
import subprocess
import logging
import json
from datetime import datetime,timedelta
import csv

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
    filename=os.path.join('./archive_sequential', "debug_sequential_run.log"),
    datefmt='%Y-%m-%d %H:%M:%S'
)

def extract_timeseries(file_path):
    # Dummy extraction implementation.
    logging.debug(f"Extracting timeseries from {file_path}")
    # In a real implementation, this would parse the file.
    return 1, [{"name": "ts", "type": "dummy", "interval": 1, "num_points": 10, "data": [("dummy", "date")]}]

def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    logging.debug(f"Recreating file with time limits from {start_datetime} to {end_datetime}")
    
    with open(input_file_path, 'r') as infile:
        lines = infile.readlines()
    
    out_lines = []
    # First line is typically the overall number of timeseries.
    if lines:
        out_lines.append(lines[0].strip())
    
    i = 1
    while i < len(lines):
        line = lines[i].rstrip('\n')
        tokens = line.split()
        # Heuristic: if the first token is not purely numeric, treat it as a header.
        if tokens and not tokens[0].replace('.', '', 1).isdigit():
            block_header = line
            i += 1
            filtered_data = []
            # Process data lines until a new header is detected.
            while i < len(lines):
                cur_line = lines[i].rstrip('\n')
                cur_tokens = cur_line.split()
                # Expect at least 2 tokens and a 10-character timestamp as the second token.
                if len(cur_tokens) < 2 or not (cur_tokens[1].isdigit() and len(cur_tokens[1]) == 10):
                    break
                timestamp = cur_tokens[1]
                if start_datetime <= timestamp <= end_datetime:
                    filtered_data.append(cur_line)
                i += 1
            # Update the header’s 4th token with count of filtered data.
            header_tokens = block_header.split()
            if len(header_tokens) >= 4:
                header_tokens[3] = str(len(filtered_data))
            # new_header = "  " + " ".join(header_tokens)  # Preserving a two-space indent.
            for n,m in enumerate(header_tokens):
                if n == 0:
                    new_header = "  " + m
                elif n== 2:
                    new_header = new_header+ "  " + m
                elif n== 3:
                    new_header = new_header + "   " + m           
                else:
                    new_header = new_header + " " + m
            out_lines.append(new_header)
            out_lines.extend(filtered_data)
        else:
            out_lines.append(line)
            i += 1

    with open(output_file_path, 'w') as outfile:
        outfile.write("\n".join(out_lines) + "\n")
    logging.debug(f"File with time limits saved to {output_file_path}")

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

def increment_julian_days(input_file, output_file, start_date, start_hour,end_date,end_hour):
    
    logging.debug(f"Starting increment_julian_days: input_file='{input_file}', output_file='{output_file}', start_date='{start_date}', end_date='{end_date}'")
    with open(input_file, 'r') as file:
        content = file.read()
    
    patternstartdate = r'(julianDayForStartOfRun=)(\d+)'
    patternstarttime = r'(julianHourForStartOfRun=)(\d+)'
    patternenddate = r'(julianDayForEndOfRun=)(\d+)'
    patternendtime = r'(julianHourForOfEndOfRun=)(\d+)'

    patternstartdate = r'(julianDayForStartOfRun=)(\d+)'
    updated_content = re.sub(patternstartdate,
                            lambda m: f"{m.group(1)}{start_date}",
                            content)
    updated_content = re.sub(patternstarttime,
                            lambda m: f"{m.group(1)}{start_hour}",
                            updated_content)
    updated_content = re.sub(patternenddate,
                            lambda m: f"{m.group(1)}{end_date}",
                            updated_content)
    updated_content = re.sub(patternendtime,
                            lambda m: f"{m.group(1)}{end_hour}",
                            updated_content)
    # updated_content = re.sub(patternstartdate, start_date, content)
    # updated_content = re.sub(patternenddate, end_date, updated_content)
    # Optionally, add more substitutions for time values if needed:
    # updated_content = re.sub(patternstarttime, some_time_value, updated_content)
    # updated_content = re.sub(patternendtime, some_end_time_value, updated_content)
    
    with open(output_file, 'w') as file:
        file.write(updated_content)
    logging.debug(f"Completed increment_julian_days: updated content written to '{output_file}'.")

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
def update_arguments_file(file_path, old_base, new_base, new_text):
    """
    Updates the file paths in the given arguments file by replacing occurrences of old_base with new_text.
    """
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        updated_content = content.replace(old_base, new_text)
        logging.debug(f"Arguments file '{file_path}' updated: replaced '{old_base}' with '{new_base}'.")
        return updated_content
    except Exception as e:
        logging.error(f"Failed to update arguments file '{file_path}': {e}")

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

def sequential_run(basin, days_interval, base_folder, archive_folder):
    logging.debug("Starting sequential_run")
        
    # Get paths for timeseries and arguments files within the run folder.
    ts_file = os.path.join(base_folder, 'ts_original.txt')
    args_file = os.path.join(base_folder, 'arguments.txt')
    # Define the base start and end datetimes.
    # base_start = datetime.strptime("2008040518", "%Y%m%d%H")
    # base_end   = datetime.strptime("2008041412", "%Y%m%d%H")
    start, end = extract_julianDays(args_file)

    base_start = custom_to_gregorian(start, 24)
    base_end   = custom_to_gregorian(end, 24)
        # Convert Gregorian to custom
    # print(gregorian_to_custom("2008071518"))  # Should print (39642, 24)
    # print(gregorian_to_custom("2008080812"))  # Should print (39667, 6)
    
    # # Convert custom to Gregorian
    # print(custom_to_gregorian(39642, 24).strftime('%Y%m%d%H'))  # Should print 2008071518
    # print(custom_to_gregorian(39667, 6).strftime('%Y%m%d%H'))   # Should print 2008080812
    base_start_custom = gregorian_to_custom(base_start)

    # print('base_start', base_start,base_start_custom) 
    # print('base_end', base_end, gregorian_to_custom(base_end))  
    # print('difference in days', (base_end - base_start).days)
    # print('difference in hours', (base_end - base_start).seconds//3600)
    number_of_intervals = ((end - start))//days_interval
    print('number_of_intervals', number_of_intervals)
    print('days_interval', days_interval)
 
    # print('base_start', gregorian_to_custom(base_start)) 
    # print('base_end', gregorian_to_custom(base_end))  
    

    os.makedirs(archive_folder, exist_ok=True)
    
    for i in range(number_of_intervals):
        print(i)
        run_folder = os.path.join(archive_folder, f'run_{i+1}')
        try:
            shutil.copytree(base_folder, run_folder, dirs_exist_ok=True)
            logging.info(f"Copied base folder to {run_folder}")
        except Exception as e:
            logging.error(f"Error copying base folder to {run_folder}: {e}")
            continue
        
        # Copy the resj executable into the run folder.
        resj_src = './bin/resj'
        resj_dst = os.path.join(run_folder, 'resj')
        try:
            shutil.copy2(resj_src, resj_dst)
            os.chmod(resj_dst, 0o755)
            logging.debug(f"Copied resj executable to {resj_dst}")
        except Exception as e:
            logging.error(f"Error copying resj executable to {run_folder}: {e}")
            continue
        
        args_file = os.path.join(run_folder, 'arguments.txt')
        
        # Update the arguments file to fix path references.
        old_path = "$"
        new_path = run_folder  # Use run folder as new base.
        new_text = "./"         # And replace with a relative path.
        updated_content = update_arguments_file(args_file, old_path, new_path, new_text)
        if updated_content is not None:
            with open(args_file, 'w') as f:
                f.write(updated_content)
            # Calculate new start and end "custom" days as strings for re.sub replacement:
        start_day = base_start_custom[0] + i * days_interval
        start_hour = base_start_custom[1]
        end_day   = base_start_custom[0] + (i + 1) * days_interval
        end_hour = base_start_custom[1]
        # Optionally, if you need the hour too (keeping the same hour as base_start_custom[1]):
        start_date_str = f"{start_day}"  # or, if needed, format it further
        end_date_str   = f"{end_day}"
        # Increment Julian days in the arguments file.
        # increment_julian_days(args_file, args_file,base_start_custom+(i)*days_interval, base_start_custom +(i + 1)*days_interval)
        increment_julian_days(args_file, args_file, start_date_str, start_hour, end_date_str,end_hour)
        # Compute start and end datetimes for this iteration.
        current_start = base_start + timedelta(days=i * days_interval)
        current_end   = base_end + timedelta(days=i * days_interval)
        start_datetime_str = current_start.strftime("%Y%m%d%H")
        end_datetime_str   = current_end.strftime("%Y%m%d%H")
 
        # print('current_start', current_start)
        # print('current_end', current_end)
 

        print('-----------------------------------')
        start_datetime_str = custom_to_gregorian(start_day, start_hour).strftime('%Y%m%d%H')
        end_datetime_str =  custom_to_gregorian(end_day, end_hour).strftime('%Y%m%d%H')
        print('start_datetime_str', start_datetime_str)
        print('end_datetime_str', end_datetime_str)
        # Recreate the timeseries file with time limits using the updated dates.
        output_ts_file = os.path.join(run_folder, 'ts.txt')
        recreate_file_with_time_limits(ts_file, output_ts_file, start_datetime_str, end_datetime_str)
        
        # Run the external process (resj) in the current run folder.
        logging.debug(f"Starting external process resj in {run_folder} ...")

        if i == 0:
            statesI_file_original = base_folder + 'statesI_original.txt'
            statesI_file = base_folder + 'statesI.txt'
            statesO_file = base_folder + 'statesO.txt'
            # output_ts_file_path = base_folder + 'output.txt'
            # csv_output_file = base_folder + 'modified_data.csv'
        else:
            prev_run_folder = os.path.join(archive_folder, f'run_{i}/')
            statesI_file_original = base_folder + 'statesI_original.txt'
            statesI_file = prev_run_folder + 'statesI.txt'
            statesO_file = prev_run_folder + 'statesO.txt'
            # output_ts_file_path = prev_run_folder + 'output.txt'
            # csv_output_file = base_folder + 'modified_data.csv'

            original_statesI_data = read_statesI(statesI_file_original)
            compare_and_update_states(statesI_file, statesO_file, statesI_file)
            logging.info(f"Modified statesI.txt for iteration {i+1}")

            # write_to_csv(csv_output_file, statesI_file, i+1)
            # logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")
        try:
            process = subprocess.Popen(['./resj', 'arguments.txt'],
                                       cwd=run_folder,
                                       stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()
            if process.returncode == 0:
                logging.info(f"Process for sequential run iteration {i+1} completed successfully.")
            else:
                logging.error(f"Process failed in sequential run iteration {i+1}")
                logging.error(stderr.decode().strip())
        except Exception as e:
            logging.error(f"Error running external process in {run_folder}: {e}")
    
    logging.info("Sequential run completed.")

if __name__ == "__main__":

    # basin= 'mmdn6grl'
    basin= 'LRI2res'

    base_folder = f'./testData/{basin}_sequential/'
    archive_folder = f'./archive_{basin}_sequential'
        
    statesI_file_original = base_folder + 'statesI_original.txt'
    statesI_file = base_folder + 'statesI.txt'
    statesO_file = base_folder + 'statesO.txt'
    output_ts_file_path = base_folder + 'output.txt'
    csv_output_file = archive_folder + 'modified_data.csv'
    sequential_run(basin, 60, base_folder, archive_folder)


    # print('2008040518 to custom', gregorian_to_custom('2008040518'))
    # print('39541, 24 to gregorian', custom_to_gregorian(39541, 24).strftime('%Y%m%d%H'))