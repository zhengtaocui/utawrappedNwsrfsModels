import subprocess
import os
import shutil
import random
import math
import csv
import re
from collections import defaultdict
from datetime import datetime, timedelta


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

def extract_timeseries(file_path):
    with open(file_path, 'r') as file:
        content = file.read()

    # Extract the number of timeseries
    num_timeseries = int(content.strip().split('\n')[0])

    # Regular expressions for matching the different line types
    header_pattern = re.compile(r'^\s*(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s*$')
    data_pattern = re.compile(r'^\s*(-?\d+\.?\d*)\s+(\d+)\s*$')

    timeseries = []
    current_series = None

    for line in content.strip().split('\n')[1:]:  # Skip the first line
        header_match = header_pattern.match(line)
        if header_match:
            if current_series:
                timeseries.append(current_series)
            name, type_, interval, num_points, measurement, unit = header_match.groups()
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

    if current_series:
        timeseries.append(current_series)

    return num_timeseries, timeseries
def increment_julian_days(input_file, output_file, days_to_add):
    with open(input_file, 'r') as file:
        content = file.read()

    # Define the pattern to match lines with 'Day' in the variable name
    pattern = r'(julian\w*Day\w*=)(\d+)'

    # Function to increment the Julian day
    def increment_day(match):
        var_name, day = match.groups()
        new_day = int(day) + days_to_add
        print(f"Incrementing {var_name} from {day} to {new_day}")
        return f"{var_name}{new_day}"

    # Replace the matched patterns
    updated_content = re.sub(pattern, increment_day, content)

    with open(output_file, 'w') as file:
        file.write(updated_content)

def compare_and_update_states(statesI_path, statesO_path, new_statesI_path):
    def read_states_file(file_path):
        data = {}
        with open(file_path, 'r') as file:
            for line in file:
                key, value = line.strip().split('=')
                # Preserve the original string representation
                data[key] = [value, type(value)]
        return data

    def write_value(data, key):
        # Check if the value is numeric
        if data[key][1] == int:
            # print(key, ':', data[key][0], '->', int(data[key][0]))
            return  int(data[key][0])
        elif data[key][1] == float:
            # print(key, ':', data[key][0], '->', str(float(data[key][0])))
            return str(float(data[key][0]))
        elif data[key][1] == str:
            # print(key, ':', data[key][0], '->', str(data[key][0]))
            return str(data[key][0])

    # Read statesI.txt and statesO.txt
    statesI = read_states_file(statesI_path)
    statesO = read_states_file(statesO_path)

    # Compare and update statesI
    for key in statesI.keys():
        if key in statesO:
            statesI[key] = statesO[key]

    # Write the updated statesI to new_statesI.txt
    with open(new_statesI_path, 'w') as file:
        for key, value in statesI.items():
            file.write(f"{key}={write_value(statesI, key)}\n")

    print(f"New statesI file created: {new_statesI_path}")

def read_statesI(file_path):
    data = {}
    with open(file_path, 'r') as file:
        for line in file:
            key, value = line.strip().split('=')
            try:
                data[key] = float(value)
            except ValueError:
                data[key] = value
    return data

def write_statesI(file_path, data):
    with open(file_path, 'w') as file:
        for key, value in data.items():
            if isinstance(value, float):
                file.write(f"{key}={value:.6f}\n")
            else:
                file.write(f"{key}={value}\n")

def vary_float_values(data):
    for key, value in data.items():
        if isinstance(value, float):
            if 'BLENDTS' not in key.split('_') and 'BLENDTBL' not in key.split('_'):
                #print(key, ' ', 'wrong')
                variation_factor = random.uniform(0.92, 1.10)
                variation_ADD = 5*random.uniform(0.92, 1.10)
                data[key] = round(value * variation_factor + variation_ADD,6)
            else:
                data[key] = int(value)      
        else:
            data[key] = value    
    return data
def write_to_csv(file_path, data, iteration):
    # Check if file exists to determine if we need to write headers
    file_exists = os.path.isfile(file_path)
    
    with open(file_path, 'a', newline='') as csvfile:
        fieldnames = ['iteration'] + list(data.keys())
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
        
        row_data = {'iteration': iteration}
        row_data.update(data)
        writer.writerow(row_data)
        
def recreate_timesereis_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    
    start_datetime = datetime.strptime(start_datetime, "%Y%m%d%H")
    end_datetime = datetime.strptime(end_datetime, "%Y%m%d%H")

    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")

        for ts in timeseries:
            filtered_data = [
                (value, date_time) for value, date_time in ts['data']
                if start_datetime <= datetime.strptime(date_time, "%Y%m%d%H") <= end_datetime
            ]

            if filtered_data:
                outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {len(filtered_data)} {ts['measurement']} {ts['unit']}\n")
                for value, date_time in filtered_data:
                    outfile.write(f"{value:.6f} {date_time}\n")

    print(f"File recreated with time limits and saved to {output_file_path}")




def transform_to_reverse_cumulative(timeseries, horizon_days):
    def parse_datetime(date_str):
        return datetime.strptime(date_str, "%Y%m%d%H")

    def format_datetime(dt):
        return dt.strftime("%Y%m%d%H")

    transformed_timeseries = []

    for ts in timeseries:
        daily_data = defaultdict(list)
        
        # Group data by day
        for value, date_time in ts['data']:
            day = parse_datetime(date_time).date()
            daily_data[day].append((value, date_time))

        # Sort days
        sorted_days = sorted(daily_data.keys())

        transformed_data = []
        for i, day in enumerate(sorted_days):
            future_days = sorted_days[i:i+horizon_days]
            reverse_cumulative = sum(
                value
                for future_day in future_days
                for value, _ in daily_data[future_day]
            )
            
            # Use the first timestamp of the day for the transformed data
            transformed_data.append((reverse_cumulative, daily_data[day][0][1]))

        transformed_ts = ts.copy()
        transformed_ts['data'] = transformed_data
        transformed_ts['num_points'] = len(transformed_data)
        transformed_timeseries.append(transformed_ts)

    return transformed_timeseries

# Usage example
def recreate_timesereis_file_with_time_limits(input_file_path, output_file_path, horizon_days):
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    transformed_timeseries = transform_to_reverse_cumulative(timeseries, horizon_days)

    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")

        for ts in transformed_timeseries:
            outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {ts['num_points']} {ts['measurement']} {ts['unit']}\n")
            for value, date_time in ts['data']:
                outfile.write(f"{value:.6f} {date_time}\n")

    print(f"File recreated with reverse cumulative values and saved to {output_file_path}")

def safe_copy(src, dst):
    try:
        shutil.copy2(src, dst)
        print(f"Successfully copied {src} to {dst}")
    except FileNotFoundError:
        print(f"Warning: {src} not found. Skipping copy operation.")
    except PermissionError:
        print(f"Error: Permission denied when trying to copy {src}.")
    except Exception as e:
        print(f"An unexpected error occurred while copying the file: {e}")
        


# Important Note: this source code contains functions for the following purposes

#1

def sensetivity_analysis(max_iterations):
    '''
    1. populating the initial values of parameter in the statesI.txt file to observe the impact of and sensetivity to these parameters
    '''


    for i in range(max_iterations):
        print(f"\nIteration {i+1}/{max_iterations}")

        # Read and modify statesI.txt
        original_statesI_data = read_statesI(statesI_file_original)
        modified_statesI_data = vary_float_values(original_statesI_data)
        for m,n in modified_statesI_data.items():
            print(m,'    ', n)
            
        write_statesI(statesI_file, modified_statesI_data)
        print(f"Modified statesI.txt for iteration {i+1}")
        
        # Write modified data to CSV
        write_to_csv(csv_output_file, modified_statesI_data, i+1)
        print(f"Saved modified data for iteration {i+1} to {csv_output_file}")

        # Run the external process
        process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
    
        #print(stdout.decode())
        #print(stderr.decode())
        print('process.returncode:', process.returncode)
        



        # In the main loop
        if process.returncode == 0:
            print(f"Process for iteration {i+1} completed successfully")
            
            safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
            safe_copy(output_file, os.path.join(archive_folder, f'output_{i+1}.txt'))
            safe_copy('./testData/mmdn6grl/statesO.txt', os.path.join(archive_folder, f'stateO_{i+1}.txt'))


    print("\nAll iterations completed.")
#2 

def sequential_run(number_of_intervals, days_interval):
    '''
    2.1, changing the start and enddates of simulation in the control file (i.e., arguments.txt so that it sequentially run different time horizons of a simulation). 
    Note. this has to be accompanied by a change to atleast the input timeseries file (ts.txt)
    '''
    
    '''
    2.2, populating the statesI.txt file so it can update the initial states of the model from previous runs. This should be done by reading the output.txt file and is yet to be implemented
    '''
       

    # read the original timeseries file (expected to have a longer timesereies data) to get information on the number of timie series and their
    # start and end dates of the simulation
    num_timeseries, timeseries = extract_timeseries(input_ts_file_path)      # get information on the original timeseries
    start_datetime = timeseries[0]['data'][0][1] # Example start date and time (YYYYMMDDHH)
    end_datetime = timeseries[0]['data'][-1][1]   # Example end date and time (YYYYMMDDHH)     
    julien_start_datetime = gregorian_to_custom(start_datetime) 
    julien_end_datetime = gregorian_to_custom(end_datetime) 
    # check if the start and end dates of the simulation are within the time series data
    if julien_end_datetime < julien_start_datetime + number_of_intervals*days_interval:
        print(f"Warning: The start and end dates of the simulation are outside the time series data. Skipping simulation.")
        return
    else:
        for i in range(number_of_intervals):
            print("attempting to run for ", start_datetime + timedelta(days = days_to_add), ' to ', end_datetime + timedelta(days = days_to_add))
            days_to_add = (i+1)*days_interval  # Change this to the number of days you want to add

            # Always use the original input file
            increment_julian_days(input_args_file, resj_argument, days_to_add)
            
            recreate_timesereis_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime + timedelta(days = days_to_add), end_datetime + timedelta(days = days_to_add))

            # Run the external process
            process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()
        
            #print(stdout.decode())
            #print(stderr.decode())
            print(process.returncode)
            



            if process.returncode == 0:
                print(f"Process for iteration {i+1} completed successfully")
                
                # This function  updates the initial states of the model from  runs just conducted to prepare the statesI.txt for the next run
                compare_and_update_states(statesI_file_original, statesO_file_path, statesI_file_original)

    
                safe_copy(output_args_file, os.path.join(archive_folder, f'arguments_{i+1}.txt'))
                safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
                safe_copy(output_ts_file_path, os.path.join(archive_folder, f'ts_{i+1}.txt'))
                safe_copy(output_file, os.path.join(archive_folder, f'output_{i+1}.txt'))
                safe_copy(statesO_file_path, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
            
 
#3
'''
3. preparing a revers cummulative timeseries so that conditional application of a release and/or withdrawal rule can be applied based on forecasts. This might be needed incase
changing the current resj code for this purpose ends up being too complicated.

'''
def conditional_run():

    # read the original timeseries file (expected to have a longer timesereies data) to get information on the number of timie series and their
    # start and end dates of the simulation
    num_timeseries, timeseries = extract_timeseries(input_ts_file_path)      # get information on the original timeseries
    start_datetime = timeseries[0]['data'][0][1] # Example start date and time (YYYYMMDDHH)
    end_datetime = timeseries[0]['data'][-1][1]   # Example end date and time (YYYYMMDDHH)     
    julien_start_datetime = gregorian_to_custom(start_datetime) 
    julien_end_datetime = gregorian_to_custom(end_datetime) 
    output_cummulative_ts_file_path = r'./testData/mmdn6grl/ts_reverse_cumulative.txt'
    horizon_days = 7  # Set the horizon for reverse cumulative calculation
 
    if julien_end_datetime < julien_start_datetime + number_of_intervals*days_interval:
        print(f"Warning: The start and end dates of the simulation are outside the time series data. Skipping simulation.")
        return
    else:
        for i in range(max_iterations):
            print(f"\nIteration {i+1}/{max_iterations}")
            days_to_add = (i+1)*0  # Change this to the number of days you want to add

            # Always use the original input file
            increment_julian_days(input_args_file, resj_argument, days_to_add)
            recreate_timesereis_file_with_time_limits(input_ts_file_path, output_ts_file_path, start_datetime + timedelta(days = days_to_add), end_datetime + timedelta(days = days_to_add))


            # This function  updates the initial states of the model from  runs just conducted to prepare the statesI.txt for the next run
            compare_and_update_states(statesI_file_original, statesO_file_path, statesI_file_original)


            # Run the external process
            process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()
        
            #print(stdout.decode())
            #print(stderr.decode())
            print(process.returncode)
            



            if process.returncode == 0:
                print(f"Process for iteration {i+1} completed successfully")
                
                safe_copy(output_args_file, os.path.join(archive_folder, f'arguments_{i+1}.txt'))
                safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
                safe_copy(output_ts_file_path, os.path.join(archive_folder, f'ts_{i+1}.txt'))
                safe_copy(output_file, os.path.join(archive_folder, f'output_{i+1}.txt'))
                safe_copy('./testData/mmdn6grl/statesO.txt', os.path.join(archive_folder, f'stateO_{i+1}.txt'))   

if __name__ == "__main__":
    # all manupilated files (e.g., arguments.txt, ts.txt, statesI.txt, statesO.txt, ouput.txt) will be archived to a separate folder
    archive_folder = './archive'
    # Ensure the archive folder exists
    os.makedirs(archive_folder, exist_ok=True)
        
    resj_argument = './testData/mmdn6grl/arguments.txt'
    input_args_file = r'./testData/mmdn6grl/original_arguments.txt'
    output_args_file = r'./testData/mmdn6grl/arguments.txt'


    statesI_file_original = './testData/mmdn6grl/statesI_original.txt'
    statesI_file = './testData/mmdn6grl/statesI.txt'
    output_file = './testData/mmdn6grl/output.txt'
    
    statesO_file_path = './testData/mmdn6grl/statesO.txt'
    
    input_ts_file_path = r'./testData/mmdn6grl/ts_original.txt'
    output_ts_file_path = r'./testData/mmdn6grl/ts.txt'
    

    csv_output_file = './modified_data.csv' 
    max_iterations = 10 # the number of different simulations
    
    # 1
    sensetivity_analysis(max_iterations)
    
    
    
    # 2 
    '''
    number_of_intervals = 2
    days_interval = 2
    sequential_run(number_of_intervals, days_interval)
    '''
    
    #  3
    # conditional_run()