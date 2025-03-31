import os
import re
import shutil
import subprocess
import logging
import json
from datetime import datetime,timedelta
import csv
import sys
import time
from collections import defaultdict
from pathlib import Path
import pandas as pd
import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import argparse
from concatenate_observed_and_forecast_timeseries import *
from get_set_statesI import *


def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    logging.debug(f"=== Starting file recreation ===")
    logging.debug(f"Input file: {input_file_path}")
    logging.debug(f"Output file: {output_file_path}")
    logging.debug(f"Time range: {start_datetime} to {end_datetime}")
    
    with open(input_file_path, 'r') as infile:
        lines = infile.readlines()
        logging.debug(f"Read {len(lines)} lines from input file")
    
    out_lines = []
    if lines:
        out_lines.append(lines[0].strip())
        logging.debug(f"First line (header): {lines[0].strip()}")
    
    i = 1
    block_count = 0
    while i < len(lines):
        line = lines[i].rstrip('\n')
        tokens = line.split()
        
        if tokens and not tokens[0].replace('.', '', 1).isdigit():
            block_count += 1
            logging.debug(f"\nProcessing block #{block_count}")
            logging.debug(f"Block header: {line}")
            
            block_header = line
            i += 1
            filtered_data = []
            data_count = 0
            filtered_count = 0
            
            while i < len(lines):
                cur_line = lines[i].rstrip('\n')
                cur_tokens = cur_line.split()
                if len(cur_tokens) < 2 or not (cur_tokens[1].isdigit() and len(cur_tokens[1]) == 10):
                    break
                
                data_count += 1
                timestamp = cur_tokens[1]
                if start_datetime <= timestamp < end_datetime:
                    print('selected timestamp for timeseries ',timestamp ,'cur_line ',cur_line)
                    filtered_data.append(cur_line)
                    filtered_count += 1
                    logging.debug(f"Keeping data point: {cur_line}")
                else:
                    logging.debug(f"Filtering out data point: {cur_line}")
                i += 1
            
            logging.debug(f"Block stats: {data_count} total points, {filtered_count} kept")
            
            header_tokens = block_header.split()
            if len(header_tokens) >= 4:
                old_count = header_tokens[3]
                header_tokens[3] = str(len(filtered_data))
                logging.debug(f"Updated point count in header from {old_count} to {header_tokens[3]}")
            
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
    logging.debug(f"Wrote {len(out_lines)} lines to output file")
    logging.debug(f"=== File recreation completed ===\n")
def recreate_file_with_time_limits_from_memory(lines, output_file_path, start_datetime, end_datetime):
    logging.debug(f"=== Starting file recreation ===")
    logging.debug(f"Output file: {output_file_path}")
    logging.debug(f"Time range: {start_datetime} to {end_datetime}")
    
    # Handle case where lines is a list of PosixPath objects
    if isinstance(lines, list) and lines and isinstance(lines[0], Path):
        input_file = str(lines[0])
        with open(input_file, 'r') as f:
            lines = f.readlines()
    
    logging.debug(f"Read {len(lines)} lines from input file")
    
    out_lines = []
    if lines:
        out_lines.append(lines[0].strip())
        logging.debug(f"First line (header): {lines[0].strip()}")
    
    # Rest of your existing function remains the same
    i = 1
    block_count = 0
    while i < len(lines):
        line = lines[i].rstrip('\n')
        tokens = line.split()
        
        if tokens and not tokens[0].replace('.', '', 1).isdigit():
            block_count += 1
            logging.debug(f"\nProcessing block #{block_count}")
            logging.debug(f"Block header: {line}")
            
            block_header = line
            i += 1
            filtered_data = []
            data_count = 0
            filtered_count = 0
            
            while i < len(lines):
                cur_line = lines[i].rstrip('\n')
                cur_tokens = cur_line.split()
                if len(cur_tokens) < 2 or not (cur_tokens[1].isdigit() and len(cur_tokens[1]) == 10):
                    break
                
                data_count += 1
                timestamp = cur_tokens[1]
                if start_datetime <= timestamp < end_datetime:
                    print('selected timestamp for timeseries ',timestamp ,'cur_line ',cur_line)
                    filtered_data.append(cur_line)
                    filtered_count += 1
                    logging.debug(f"Keeping data point: {cur_line}")
                else:
                    logging.debug(f"Filtering out data point: {cur_line}")
                i += 1
            
            logging.debug(f"Block stats: {data_count} total points, {filtered_count} kept")
            
            header_tokens = block_header.split()
            if len(header_tokens) >= 4:
                old_count = header_tokens[3]
                header_tokens[3] = str(len(filtered_data))
                logging.debug(f"Updated point count in header from {old_count} to {header_tokens[3]}")
            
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
    logging.debug(f"Wrote {len(out_lines)} lines to output file")
    logging.debug(f"=== File recreation completed ===\n")

# def compare_and_update_states(statesI_path, statesO_path, new_statesI_path):
#     logging.debug(f"\n=== Starting state comparison and update ===")
#     logging.debug(f"Original statesI: {statesI_path}")
#     logging.debug(f"statesO: {statesO_path}")
#     logging.debug(f"New statesI: {new_statesI_path}")
    
#     def read_states_file(file_path):
#         data = {}
#         logging.debug(f"Reading states from: {file_path}")
#         with open(file_path, 'r') as file:
#             for line in file:
#                 if '=' not in line:
#                     continue
#                 key, value = line.strip().split('=')
#                 try:
#                     float_val = float(value)
#                     if float_val.is_integer():
#                         data[key] = [int(float_val), int]
#                     else:
#                         data[key] = [float_val, float]
#                 except ValueError:
#                     data[key] = [value, str]
#                 logging.debug(f"Read state: {key} = {data[key][0]} ({data[key][1]})")
#         return data

    # def write_value(value, value_type):
    #     if value_type == int:
    #         return str(int(value))
    #     elif value_type == float:
    #         return f"{float(value):.6f}"
    #     return str(value)

    # try:
    #     statesI = read_states_file(statesI_path)
    #     statesO = read_states_file(statesO_path)
        
    #     logging.debug(f"\nComparing states:")
    #     updated_states = statesI.copy()
        
    #     for key in statesI.keys():
    #         if key in statesO:
    #             old_val = updated_states[key][0]
    #             updated_states[key] = statesO[key]
    #             logging.debug(f"State {key}: {old_val} -> {statesO[key][0]}")
    #         else:
    #             logging.debug(f"State {key} not found in statesO, keeping original value: {updated_states[key][0]}")
        
    #     logging.debug(f"\nWriting new states file: {new_statesI_path}")
    #     with open(new_statesI_path, 'w') as file:
    #         for key, (value, value_type) in sorted(updated_states.items()):
    #             written_value = write_value(value, value_type)
    #             file.write(f"{key}={written_value}\n")
    #             logging.debug(f"Wrote: {key}={written_value}")
        
    #     logging.debug("=== State comparison and update completed ===\n")
        
    # except Exception as e:
    #     logging.error(f"Error in compare_and_update_states: {str(e)}")
    #     logging.error(f"Stack trace:", exc_info=True)
    #     raise

# Define the epoch (starting point) for the custom system
EPOCH = datetime(1900, 1, 1)

def gregorian_to_custom(gregorian_dt):
    """
    Convert a Gregorian datetime to the custom datetime system.
    
    :param gregorian_dt: A datetime object or a string in format 'YYYYMMDDHH'
    :return: A tuple of (days, hours) in the custom system
    """
    if isinstance(gregorian_dt, str):
        try:
            gregorian_dt = datetime.strptime(gregorian_dt, '%Y%m%d%H')
        except ValueError:
            raise ValueError("Invalid datetime format. Expected 'YYYYMMDDHH'")
    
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

def setup_logging(archive_folder):
    """Setup detailed logging configuration"""
    try:
        os.makedirs(archive_folder, exist_ok=True)
        logger = logging.getLogger()
        logger.setLevel(logging.DEBUG)
        logger.handlers = []
        
        # Detailed file handler
        file_handler = logging.FileHandler(os.path.join(archive_folder, "debug_sequential_run.log"))
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(funcName)s() - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        # Console handler (less verbose)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        logging.debug("Logging setup completed")
        
    except Exception as e:
        print(f"Failed to setup logging: {e}", file=sys.stderr)
        raise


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
                'measurement': measurement,
                'unit': unit
            }

            # current_series = {
            #     'name': name,
            #     'type': type_,
            #     'interval': int(interval),
            #     'num_points': int(num_points),
            #     'measurement': measurement,
            #     'unit': unit,
            #     'data': []
            # }
        # else:
        #     data_match = data_pattern.match(line)
            # if data_match and current_series:
            #     value, date_time = data_match.groups()
            #     current_series['data'].append((float(value), date_time))

    if current_series:
        timeseries.append(current_series)
        
    timeseries_data = []
    for ts in timeseries:
        timeseries_data.append('_'.join([ts['name'], ts['type'],str(ts['interval']),ts['measurement'],ts['unit']]))        
    # for t in timeseries_data:
    #     print(t)
    return timeseries_data

# def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
#     logging.debug(f"=== Starting file recreation ===")
#     logging.debug(f"Input file: {input_file_path}")
#     logging.debug(f"Output file: {output_file_path}")
#     logging.debug(f"Time range: {start_datetime} to {end_datetime}")
    
#     with open(input_file_path, 'r') as infile:
#         lines = infile.readlines()
#         logging.debug(f"Read {len(lines)} lines from input file")
    
#     out_lines = []
#     if lines:
#         out_lines.append(lines[0].strip())
#         logging.debug(f"First line (header): {lines[0].strip()}")
    
#     i = 1
#     block_count = 0
#     while i < len(lines):
#         line = lines[i].rstrip('\n')
#         tokens = line.split()
        
#         if tokens and not tokens[0].replace('.', '', 1).isdigit():
#             block_count += 1
#             logging.debug(f"\nProcessing block #{block_count}")
#             logging.debug(f"Block header: {line}")
            
#             block_header = line
#             i += 1
#             filtered_data = []
#             data_count = 0
#             filtered_count = 0
            
#             while i < len(lines):
#                 cur_line = lines[i].rstrip('\n')
#                 cur_tokens = cur_line.split()
#                 if len(cur_tokens) < 2 or not (cur_tokens[1].isdigit() and len(cur_tokens[1]) == 10):
#                     break
                
#                 data_count += 1
#                 timestamp = cur_tokens[1]
#                 if start_datetime <= timestamp <= end_datetime:
#                     filtered_data.append(cur_line)
#                 i += 1
#             # Update the header’s 4th token with count of filtered data.
#             header_tokens = block_header.split()
#             if len(header_tokens) >= 4:
#                 header_tokens[3] = str(len(filtered_data))
#             # new_header = "  " + " ".join(header_tokens)  # Preserving a two-space indent.
#             for n,m in enumerate(header_tokens):
#                 if n == 0:
#                     new_header = "  " + m
#                 elif n== 2:
#                     new_header = new_header+ "  " + m
#                 elif n== 3:
#                     new_header = new_header + "   " + m           
#                 else:
#                     new_header = new_header + " " + m
#             out_lines.append(new_header)
#             out_lines.extend(filtered_data)
#         else:
#             out_lines.append(line)
#             i += 1

#     with open(output_file_path, 'w') as outfile:
#         outfile.write("\n".join(out_lines) + "\n")
#     logging.debug(f"File with time limits saved to {output_file_path}")

def compare_and_update_states(statesI_path, statesO_path, new_statesI_path):
    """Update states from statesO to a new statesI file."""
    logging.debug(f"Comparing and updating states from {statesI_path} with {statesO_path}")
    
    def read_states_file(file_path):
        data = {}
        with open(file_path, 'r') as file:
            for line in file:
                if '=' not in line:
                    continue
                key, value = line.strip().split('=')
                try:
                    # Try to convert to float first
                    float_val = float(value)
                    # If it's a whole number, convert to int
                    if float_val.is_integer():
                        data[key] = [int(float_val), int]
                    else:
                        data[key] = [float_val, float]
                except ValueError:
                    # If conversion fails, keep as string
                    data[key] = [value, str]
                logging.debug(f"Read {key} = {data[key][0]} ({data[key][1]})")
        return data

    def write_value(value, value_type):
        if value_type == int:
            return str(int(value))
        elif value_type == float:
            return f"{float(value):.6f}"
        return str(value)

    try:
        statesI = read_states_file(statesI_path)
        statesO = read_states_file(statesO_path)
        
        # Create a new dictionary for updated values
        updated_states = statesI.copy()
        
        # Update values from statesO
        for key in statesI.keys():
            if key in statesO:
                updated_states[key] = statesO[key]
                logging.debug(f"Updating {key} to {statesO[key][0]} ({statesO[key][1]})")
        
        # Write to a new file
        with open(new_statesI_path, 'w') as file:
            for key, (value, value_type) in sorted(updated_states.items()):
                file.write(f"{key}={write_value(value, value_type)}\n")
        
        logging.debug(f"New states file created: {new_statesI_path}")
        
    except Exception as e:
        logging.error(f"Error in compare_and_update_states: {e}")
        raise

def increment_julian_days(input_file, output_file, start_date, start_hour, end_date, end_hour):
    logging.debug(f"Starting increment_julian_days: input_file='{input_file}', output_file='{output_file}', start_date='{start_date}', end_date='{end_date}'")
    with open(input_file, 'r') as file:
        content = file.read()
    
    patternstartdate = r'(julianDayForStartOfRun=)(\d+)'

    patternjulianDayForStartOfDriverTsData = r'(julianDayForStartOfDriverTsData=)(\d+)'
    patternjulianHourForStartOfDriverTsData = r'(julianHourForStartOfDriverTsData=)(\d+)'

    patternstarttime = r'(julianHourForStartOfRun=)(\d+)'
    patternenddate = r'(julianDayForEndOfRun=)(\d+)'

    patternenddate = r'(julianDayForEndOfRun=)(\d+)'

    patternendtime = r'(julianHourForEndOfRun=)(\d+)'

    updated_content = re.sub(patternstartdate, lambda m: f"{m.group(1)}{start_date}", content)
    updated_content = re.sub(patternstarttime, lambda m: f"{m.group(1)}{start_hour}", updated_content)

    updated_content = re.sub(patternjulianDayForStartOfDriverTsData, lambda m: f"{m.group(1)}{start_date}", updated_content)
    updated_content = re.sub(patternjulianHourForStartOfDriverTsData, lambda m: f"{m.group(1)}{start_hour}", updated_content)

    updated_content = re.sub(patternenddate, lambda m: f"{m.group(1)}{end_date}", updated_content)
    updated_content = re.sub(patternendtime, lambda m: f"{m.group(1)}{end_hour}", updated_content)
    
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

def validate_input_files(base_folder):
    if not os.access(base_folder, os.R_OK):
        raise PermissionError(f"No read permission for folder: {base_folder}")
    
    required_files = ['ts_original.txt', 'arguments.txt', 'statesI.txt']
    for file in required_files:
        path = os.path.join(base_folder, file)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Required file not found: {path}")
        if not os.access(path, os.R_OK):
            raise PermissionError(f"No read permission for file: {path}")

def cleanup_archive(archive_folder):
    """Clean up old run folders before starting new sequential run."""
    try:
        if os.path.exists(archive_folder):
            shutil.rmtree(archive_folder)
        os.makedirs(archive_folder)
        logging.info(f"Cleaned up archive folder: {archive_folder}")
    except PermissionError:
        raise PermissionError(f"No permission to modify folder: {archive_folder}")
    except OSError as e:
        raise OSError(f"Failed to cleanup archive folder: {e}")

def verify_run_results(run_folder):
    """Verify that all expected output files exist and are non-empty."""
    required_outputs = ['statesO.txt']  # Add other required output files
    for file in required_outputs:
        path = os.path.join(run_folder, file)
        if not os.path.isfile(path):
            raise RuntimeError(f"Missing output file: {path}")
        if os.path.getsize(path) == 0:
            raise RuntimeError(f"Empty output file: {path}")
def run_resj_process(run_folder):
    """Wrapper for running resj with proper cleanup"""
    logging.debug(f"Starting resj process in {run_folder}")
    
    # Ensure clean environment for each run
    env = os.environ.copy()
    
    try:
        result = subprocess.run(
            ['./resj'],
            cwd=run_folder,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        logging.debug("resj output:")
        logging.debug(result.stdout)
        if result.stderr:
            logging.warning("resj stderr:")
            logging.warning(result.stderr)
            
    except subprocess.CalledProcessError as e:
        logging.error(f"resj process failed with return code {e.returncode}")
        logging.error("stdout:")
        logging.error(e.stdout)
        logging.error("stderr:")
        logging.error(e.stderr)
        raise
    finally:
        # Ensure cleanup
        logging.debug("Cleaning up after resj process")
def validate_run_outputs(run_folder):
    """Validate the integrity of run outputs"""
    required_files = ['statesO.txt', 'ts.txt']
    for file in required_files:
        path = os.path.join(run_folder, file)
        if not os.path.exists(path):
            raise RuntimeError(f"Required output file missing: {path}")
        
        # Validate file contents
        try:
            with open(path, 'r') as f:
                content = f.read()
                if not content.strip():
                    raise RuntimeError(f"Output file is empty: {path}")
                logging.debug(f"Validated {path}: {len(content)} bytes")
        except Exception as e:
            logging.error(f"Error validating {path}: {str(e)}")
            raise      
def save_performance_metrics(run_folder, archive_folder, run_number, ensemble_number):
    """
    Reads PerformanceMetricsO.txt from run_folder and saves it with run and ensemble numbers in archive_folder.
    
    Args:
        run_folder (str): Path to the current run folder
        archive_folder (str): Path to the archive folder
        run_number (int): Current run iteration number
        ensemble_number (int): Current ensemble number
    
    Returns:
        dict: Performance metrics data if successful, None if file not found
    """
    logging.debug(f"Processing performance metrics for run {run_number}, ensemble {ensemble_number}")
    
    # Source and destination paths
    metrics_file = os.path.join(run_folder, 'PerformanceMetricsO.txt')
    archive_metrics_file = os.path.join(
        archive_folder, 
        f'run_{run_number}', 
        f'PerformanceMetrics_run{run_number}_ensemble{ensemble_number}.txt'
    )
    
    try:
        # Read metrics
        metrics = {}
        if not os.path.exists(metrics_file):
            logging.warning(f"Performance metrics file not found: {metrics_file}")
            return None
            
        with open(metrics_file, 'r') as file:
            for line in file:
                if ':' in line:
                    key, value = line.split(':')
                    metrics[key.strip()] = float(value.strip())
                    logging.debug(f"Read metric: {key.strip()} = {value.strip()}")
        
        # Create archive directory if it doesn't exist
        os.makedirs(os.path.dirname(archive_metrics_file), exist_ok=True)
        
        # Save to archive with run and ensemble numbers
        with open(archive_metrics_file, 'w') as file:
            file.write(f"Run Number: {run_number}\n")
            file.write(f"Ensemble Number: {ensemble_number}\n")
            file.write("-" * 50 + "\n")
            for key, value in metrics.items():
                file.write(f"{key}: {value}\n")
        
        logging.info(f"Performance metrics saved to: {archive_metrics_file}")
        return metrics
        
    except Exception as e:
        logging.error(f"Error processing performance metrics: {str(e)}")
        raise

def read_performance_metrics(file_path):
    logging.debug(f"Reading performance metrics from: {file_path}")
    metrics = {}
    count = 0
    with open(file_path, 'r') as file:
        for line in file:
            if ':' in line:
                key, value = line.split(':')
                metrics[key.strip()] = float(value.strip())
                logging.debug(f"Read metric: {key.strip()} = {value.strip()}")
                count += 1
    logging.debug(f'number of lines is : {count}')
    return metrics    

def reconstruct_ensemble_timeseries_files(metadata_file, csv_file, output_dir,ensemble_idx):
    """
    Reconstructs original format timeseries files for each ensemble member.
    
    Args:
        metadata_file (str): Path to the JSON metadata file
        csv_file (str): Path to the CSV file containing the ensemble data
        output_dir (str): Directory where ensemble files will be saved
    
    Returns:
        list: Paths to created ensemble files
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Read metadata and data
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        df = pd.read_csv(csv_file, index_col='timestamp', parse_dates=True)
        
        created_files = []
        
        # Create a file for each ensemble member

        output_file = output_dir / f"ts.txt"
        
        with open(output_file, 'w') as f:
            # Write number of timeseries
            f.write(f"{metadata['num_timeseries']}\n")
            
            # Process each series
            for series in metadata['series']:
                base_name = f"{series['name']}_{series['type']}"
                column_name = f"{base_name}_ensemble_{ensemble_idx}"
                
                if column_name not in df.columns:
                    raise ValueError(f"Column {column_name} not found in CSV file")
                
                # Get data for this series
                series_data = df[column_name].dropna()
                
                # Write series header
                header = (f"  {series['name']} {series['type']}  "
                            f"{series['interval']}   {len(series_data)} "
                            f"{series['measurement']} {series['unit']}\n")
                f.write(header)
                
                # Write data points
                for timestamp, value in series_data.items():
                    date_str = timestamp.strftime('%Y%m%d%H')
                    f.write(f"{value:.6f} {date_str}\n")
        
        created_files.append(output_file)
        print(f"Created ensemble file: {output_file}")
        
        return created_files
        
    except Exception as e:
        print(f"Error reconstructing ensemble files: {str(e)}")
        return []
def extract_ts_data_and_save_as_tsTXT(run,ensemble_idx,run_folder,ts_metadata):
    result = []
    result.append(str(len(ts_metadata.keys())))
    for loc in ts_metadata.keys():
        ts_data = ts_metadata[loc]['data'][str(ensemble_idx)][run]
        result.append(f"{loc} {ts_metadata[loc]['datatype']} {ts_metadata[loc]['interval']} {len(ts_data['value'])} {ts_metadata[loc]['measurement']} {ts_metadata[loc]['unit']}")
        times = ts_data['time']
        values = ts_data['value']
        for time, value in zip(times, values):
            result.append(f"{value} {time}")
    with open(os.path.join(run_folder, 'ts.txt'), 'w') as f:
        f.write('\n'.join(result))
def extract_ts_metadata_and_save_in_statesITXT(start_time,statesI_dict,run,ensemble_idx,run_folder,ts_metadata):
    result = []
    result.append(str(len(ts_metadata.keys())))
    for loc in ts_metadata.keys():
        ts_data = ts_metadata[loc]['data'][str(ensemble_idx)][run]
        result.append(f"{loc} {ts_metadata[loc]['datatype']} {ts_metadata[loc]['interval']} {len(ts_data['value'])} {ts_metadata[loc]['measurement']} {ts_metadata[loc]['unit']}")
        times = ts_data['time']
        values = ts_data['value']
        for time, value in zip(times, values):
            if time == start_time:
                result.append(f"{value} {time}")
    with open(os.path.join(run_folder, 'statesI_vars.txt'), 'w') as f:
        f.write('\n'.join(result))   
def sequential_run(basin, days_interval, base_folder, archive_folder,num_of_ensemble,timeseries_data):
    all_metrics = {}
    # Setup logging first
    setup_logging(archive_folder)
    logging.debug("Starting sequential_run")
    
    if not isinstance(days_interval, int) or days_interval <= 0:
        raise ValueError("days_interval must be a positive integer")
    
    # Validate input files
    validate_input_files(base_folder)
    
        # Get paths
    args_original_file = os.path.join(base_folder, 'arguments.txt')
    statesI_file_original = os.path.join(base_folder, 'statesI_original.txt')
    
    start, end = extract_julianDays(args_original_file)
    base_start = custom_to_gregorian(start, 24)
    base_end = custom_to_gregorian(end, 24)
    # base_start_custom = gregorian_to_custom(base_start)
        
    number_of_intervals = (end - start + 1)//days_interval
    # search_patterns = ['TEST_QIN', 'GETT2_QIN']
    
    # # --- Define processing parameters ---
    # start_date = "2005-01-04"
    # end_date   = "2005-04-15"
    window     = 5
    history    = 10    
    start_hour = 24
    end_hour = 24  
    start_date, end_date = base_start.strftime('%Y-%m-%d'), base_end.strftime('%Y-%m-%d')
    _,ts_metadata = concatenate_observed_and_forecast_timeseries(timeseries_data, start_date, end_date, window, history)

    # Add the actual execution loop
    for i in range(number_of_intervals):
        # The initial conditions in the StatesI.txt file must be read from 
        # observed time series data whenever available and whenever 
        # relevant (e.g. storage SROT and water surface elevation ELEV, 
        # inflow SQIN and release RQOT)


        # the statesI values should be updated not from the statesO.txt but from
        # observed values whenever possible
        # these should be the same for each ensemble run,thus it shold be sufficient
        # to update them once for all ensembles

        # states_file = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"
        # states_out_file = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI_obs.txt"
        states_file = os.path.join(base_folder, "statesI.txt")
        states_out_file = os.path.join(base_folder, "statesI_obs.txt")

        # start_date = start_date 
        set_StateI_from_observed(states_file, states_out_file, start_date) 
        
        # extract_ts_metadata_and_save_in_statesITXT(start_time,statesI_dict,run,ensemble_idx,run_folder,ts_metadata)
        for j in range(1980, 1980+num_of_ensemble ):
            try:

                run_folder = os.path.join(archive_folder, f'run_{i}',f'ensemble_{j}')
                os.makedirs(run_folder, exist_ok=True)

                # Copy base folder contents to run folder
                shutil.copytree(base_folder, run_folder, dirs_exist_ok=True)
                logging.info(f"Copied base folder to {run_folder}")

                # Calculate current iteration's start and end dates
                current_start_day = start +  i*days_interval
                current_end_day = current_start_day + days_interval
                # current_end_day = min(current_start_day + days_interval - 2, end)
                start_datetime_str = custom_to_gregorian(current_start_day, start_hour).strftime('%Y%m%d%H')
                end_datetime_str = custom_to_gregorian(current_end_day, end_hour).strftime('%Y%m%d%H')
                print (i, start_datetime_str, end_datetime_str)
                # ts_file = os.path.join(run_folder, 'ts_original.txt')
                args_file = os.path.join(run_folder, 'arguments.txt')
                # Update arguments file
                increment_julian_days(args_file, 
                                os.path.join(run_folder, 'arguments.txt'),
                                current_start_day, 24,
                                current_end_day, 24)
                
                # Recreate the timeseries file with time limits
                # output_ts_file = os.path.join(run_folder, 'ts.txt')
                logging.debug(f"Recreating file with time limits from {start_datetime_str} to {end_datetime_str}")

                # recalculate the end date for the purpose of recreating the time series
                # current_end_day = min(current_start_day + days_interval - 1, end)
                # current_end_day = min(current_start_day + days_interval - 1, end)
                end_datetime_str = custom_to_gregorian(current_end_day, end_hour).strftime('%Y%m%d%H')
                #reconstruct_ensemble_timeseries_files(metadata_file, csv_file, output_dir,ensemble_idx)
                # created_file = reconstruct_ensemble_timeseries_files(metadata_file, ts_ensemble_csv_file, run_folder,j)
                # print(created_file)
                # # recreate_file_with_time_limits(ts_file, output_ts_file, start_datetime_str, end_datetime_str)
                # recreate_file_with_time_limits_from_memory(created_file, output_ts_file, start_datetime_str, end_datetime_str)
                extract_ts_data_and_save_as_tsTXT(i,j,run_folder,ts_metadata)
                
                # Handle state files from StatesO
                # however whenever possible the states data should be updated from the observed data
                # and notthe statesO.txt file as it could be subject to modelling error
                # if i == 0:
                #     # For first run, use original statesI
                #     statesI_src = os.path.join(run_folder, 'statesI_original.txt')
                #     statesI_dst = os.path.join(run_folder, 'statesI.txt')
                #     shutil.copy2(statesI_src, statesI_dst)
                #     logging.debug(f"Copied initial statesI from {statesI_src} to {statesI_dst}")
                # else:
                #     # For subsequent runs, use previous run's statesO
                #     prev_run = os.path.join(archive_folder, f'run_{i-1}',f'ensemble_{j}')
                #     statesI_src = os.path.join(run_folder, 'statesI.txt')  # Original as template
                #     statesO_src = os.path.join(prev_run, 'statesO.txt')     # Previous run's output
                #     statesI_dst = os.path.join(run_folder, 'statesI.txt')   # New run's input
                    
                #     # Verify previous run's output exists
                #     if not os.path.exists(statesO_src):
                #         raise FileNotFoundError(f"Previous run's statesO.txt not found: {statesO_src}")
                    
                #     # Update states
                #     compare_and_update_states(statesI_src, statesO_src, statesI_dst)
                prev_run = os.path.join(archive_folder, f'run_{i-1}',f'ensemble_{j}')
                statesI_src = os.path.join(run_folder, 'statesI_original.txt')
                statesI_dst = os.path.join(run_folder, 'statesI.txt')   # New run's input
                compare_and_update_states(statesI_src, states_out_file, statesI_dst)
                # Copy resj executable to run folder
                resj_src = './bin/resj'
                resj_dst = os.path.join(run_folder, 'resj')
                try:
                    shutil.copy(resj_src, resj_dst)
                    os.chmod(resj_dst, 0o755)  # Make executable
                    logging.debug(f"Copied resj executable to {resj_dst}")
                except Exception as e:
                    logging.error(f"Error copying resj executable: {e}")
                    raise

                # Update arguments file paths
                arguments_file = os.path.join(run_folder, 'arguments.txt')
                old_path = "$"  
                new_path = run_folder
                new_text = "./"
                updated_content = update_arguments_file(arguments_file, old_path, new_path, new_text)
                with open(arguments_file, 'w') as f:
                    f.write(updated_content)


                # Execute the process with local resj
                try:
                    process = subprocess.Popen(
                        ['./resj', './arguments.txt'],
                        cwd=run_folder,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True
                    )
                    stdout, stderr = process.communicate(timeout=3600)
                    
                    if process.returncode != 0:
                        error_msg = stderr if stderr else "Unknown error"
                        raise RuntimeError(f"Process failed: {error_msg}")
                    
                    # Log process output
                    if stdout:
                        logging.debug("Process stdout:")
                        logging.debug(stdout)
                    if stderr:
                        logging.warning("Process stderr:")
                        logging.warning(stderr)
                    
                except subprocess.TimeoutExpired:
                    process.kill()
                    raise RuntimeError("Process timed out after 1 hour")
                except Exception as e:
                    if process:
                        process.kill()
                    raise RuntimeError(f"Process execution failed: {str(e)}")
                
                # Verify run results before continuing
                verify_run_results(run_folder)
                validate_run_outputs(run_folder)
                # metrics = save_performance_metrics(run_folder, archive_folder, i, j)
                metrics = read_performance_metrics(os.path.join(run_folder,'PerformanceMetricsO.txt'))
                all_metrics[f"run_{i}_ensemble_{j}"] = metrics
                # all_metrics[(i, j)] = metrics
                if metrics:
                    logging.info(f"Performance metrics processed for run {i}, ensemble {j}")
                logging.info(f"Completed ensemble {j} of iteration {i+1}/{number_of_intervals}")
                
            except Exception as e:
                logging.error(f"Error in ensemble {j} of iteration {i+1}: {str(e)}")
                with open(os.path.join(archive_folder,'all_metrics.json'), 'w') as f:
                    json.dump(all_metrics, f, indent=4)
                raise
            
            # Optional: Add delay between iterations
            # time.sleep(5)
    with open(os.path.join(archive_folder,'all_metrics.json'), 'w') as f:
        json.dump(all_metrics, f, indent=4)
    logging.info("Sequential run completed successfully")
def test_validate_input_files():
    # Test case 1: All files exist
    test_folder = "./test_folder"
    os.makedirs(test_folder, exist_ok=True)
    
    # Create test files
    for file in ['ts_original.txt', 'arguments.txt', 'statesI.txt']:
        with open(os.path.join(test_folder, file), 'w') as f:
            f.write('test')
    
    try:
        validate_input_files(test_folder)
        print("Test 1 passed: All files exist")
    except FileNotFoundError as e:
        print(f"Test 1 failed: {e}")
    
    # Test case 2: Missing file
    os.remove(os.path.join(test_folder, 'statesI.txt'))
    try:
        validate_input_files(test_folder)
        print("Test 2 failed: Should have raised FileNotFoundError")
    except FileNotFoundError:
        print("Test 2 passed: Correctly detected missing file")
    
    # Cleanup
    shutil.rmtree(test_folder)

def test_cleanup_archive():
    # Test case 1: New folder
    test_archive = "./test_archive"
    try:
        cleanup_archive(test_archive)
        if os.path.exists(test_archive):
            print("Test 1 passed: Created new archive folder")
        else:
            print("Test 1 failed: Archive folder not created")
    except Exception as e:
        print(f"Test 1 failed with error: {e}")
    
    # Test case 2: Existing folder with contents
    test_file = os.path.join(test_archive, "test.txt")
    with open(test_file, 'w') as f:
        f.write('test')
    
    try:
        cleanup_archive(test_archive)
        if os.path.exists(test_archive) and not os.path.exists(test_file):
            print("Test 2 passed: Cleaned up existing archive folder")
        else:
            print("Test 2 failed: Archive folder not properly cleaned")
    except Exception as e:
        print(f"Test 2 failed with error: {e}")
    
    # Final cleanup
    shutil.rmtree(test_archive)

# if __name__ == "__main__":
    # logging.basicConfig(level=logging.INFO)
    # test_validate_input_files()
    # test_cleanup_archive()
if __name__ == "__main__":
    try:
        num_of_ensemble = 3
        metadata_file = './testData/mmdn6grl/ensemble_processed/ts_ensemble_metadata.json'
        ts_ensemble_csv_file = './testData/mmdn6grl/ensemble_processed/ts_ensemble_data.csv'
        # Define your parameters
        # basin = 'mmdn6grl'  # or any other basin from your testData folder
        basin = 'LRI2res'
        days_interval = 2    # number of days for each interval
        base_folder = f'./testData/{basin}_sequential_ensemble/'
        archive_folder = f'./archive_{basin}_sequential_ensemble'
        ts_input_file_path = os.path.join(base_folder, 'ts_original.txt')
        # timeseries_data = extract_timeseries(ts_input_file_path)
        input_data_requirements = pd.read_csv(os.path.join(base_folder,'input_time_series_data_requirements.csv'))
        #.values().to_list()
        
        print('input_data_requirements')
        timeseries_data = input_data_requirements['0'].tolist()

        # Setup logging first, before any other operations
        setup_logging(archive_folder)
        
        # Log the start of execution
        logging.info(f"Starting execution with basin={basin}, days_interval={days_interval}")
        
        # # Validate input files
        # validate_input_files(base_folder)
        
        # Clean up old runs
        cleanup_archive(archive_folder)
        
        # Run the sequential simulation
        sequential_run(basin, days_interval, base_folder, archive_folder,num_of_ensemble,timeseries_data)
        
        logging.info("Sequential run completed successfully")
        
    except FileNotFoundError as e:
        logging.error(f"File not found: {e}")
        sys.exit(1)
    except PermissionError as e:
        logging.error(f"Permission error: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Sequential run failed: {e}")
        sys.exit(1)


# Function Call Tree:

'''
__main__
├── setup_logging()                        // Sets up logging configuration
├── extract_timeseries()                   // Reads timeseries data from ts_original.txt
├── cleanup_archive()                      // Cleans up / creates archive folder
└── sequential_run()
     ├── setup_logging()                   // (Redundant/initial logging setup in run context)
     ├── validate_input_files()            // Validates the base folder files
     ├── extract_julianDays()              // Extracts julian day parameters from arguments.txt
     ├── custom_to_gregorian()             // Converts julian days to Gregorian dates
     ├── set_StateI_from_observed()        // Updates statesI using observed timeseries [imported]
     ├── Loop over iterations (i)
     │      └── For each iteration:
     │              ├── Loop over ensembles (j)
     │              │     ├── increment_julian_days()          // Updates julian day/hour in arguments file
     │              │     ├── extract_ts_data_and_save_as_tsTXT()// Recreates ts.txt with limited time range
     │              │     ├── compare_and_update_states()        // Merges states from statesO into statesI
     │              │     ├── update_arguments_file()            // Adjusts file paths in the arguments file
     │              │     ├── subprocess.Popen(['./resj', ...])    // Executes the resj model process
     │              │     ├── verify_run_results()               // Confirms expected output files exist
     │              │     ├── validate_run_outputs()             // Validates content of run outputs
     │              │     └── read_performance_metrics()         // Reads performance metrics from output file
     └── (Sequential run ends; metrics saved to all_metrics.json)

    '''