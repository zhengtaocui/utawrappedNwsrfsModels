import os
import csv
import json
import shutil
import subprocess
import logging
import random
import re
import uuid
from collections import defaultdict
import time


def parse_statesI_value(val):
    try:
        if '.' in val:
            return float(val)
        else:
            return int(val)
    except ValueError:
        return val

def modify_statesI_value(value, percentage):
    modified_value = value * (1 + (random.uniform(-percentage, percentage) / 100))
    if isinstance(value, float):
        precision = len(str(value).split('.')[1])
        return round(modified_value, precision)
    return modified_value
def get_statesI_dict(file_path):
    data_dict = {}

    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("//"):
                    continue
                if "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()
                    data_dict[key] = parse_statesI_value(value)
    else:
        print("File not found:", file_path)

    RESERVOIRS_LIST = ['PCT','BLNT2','BLN','STI','GGL','GNG']
    INFLOW_SITES_LIST = ['BLNT2','GNGT2','GGLT2','STIT2','PCTT2']
    # Lists from get_set_statesI.py
    # VARS_related_to_Reservoir_INITIALPOOLs = [k for k in data_dict.keys() if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
    # VARS_related_to_Reservoir_other = [k for k in data_dict.keys() if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] != 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Nodes = [k for k in data_dict.keys() if k.split('_')[0] == 'NODE' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Lookups = [k for k in data_dict.keys() if k.split('_')[0] == 'LOOKUP3' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_SETWITHDRAW = [k for k in data_dict.keys() if k.split('_')[0] == 'SETWITHDRAW' and k.split('_')[0]  and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Reservoir_INITIALPOOLs = []
    VARS_related_to_Reservoir_other = []
    for k in data_dict.keys():
        if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL':
            VARS_related_to_Reservoir_INITIALPOOLs.append(k)
            # print(k,'    ',data_dict[k])
        elif k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST:
            VARS_related_to_Reservoir_other.append(k)
            # print(k,'    ',data_dict[k])
    # related to LAGK'
    LAKG_KEYS =  {k:v for k,v in data_dict.items() if len(k.split('_')) > 1}
    VARS_related_to_LAGK = []
    node_keys_sorted = sorted(
        [k for k in LAKG_KEYS.keys() if k.split('_')[1] == 'LAGK' and k.split('_')[0] in INFLOW_SITES_LIST and 'BLEND' not in k.split('_')[-1]],
        key=lambda k: k.split('_')[0]
    )
    for k in node_keys_sorted:
        VARS_related_to_LAGK.append(k)

    var_dict = {
    0: VARS_related_to_Reservoir_INITIALPOOLs,
    1: VARS_related_to_Reservoir_other,
    2: VARS_related_to_Nodes,
    3: VARS_related_to_Lookups,
    4: VARS_related_to_LAGK,
    5: VARS_related_to_SETWITHDRAW
    }
    return data_dict, var_dict



def statesI_randomizer(data_dict, var_dict,percentage, vars_idx, internal_range,output_directory):

    var_list = var_dict[vars_idx]
    for j in range(internal_range):
        for var in var_list:
            # print('input',var, '    ', data_dict[var])
            data_dict[var] = modify_statesI_value(data_dict[var], percentage)
            # print('output',var, '    ', data_dict[var])
        # print(f'{vars_idx}---------')
            # Write modified values to a new statesI.txt file
        output_file_path = os.path.join(output_directory, f"statesI.txt")

        with open(output_file_path, 'w') as f:
            for key, value in data_dict.items():
             
                if isinstance(value, float):
                    f.write(f"{key}={value:.6f}\n")
                else:
                    f.write(f"{key}={value}\n")
        # print(f"Modified statesI.txt file has been written to {output_file_path}")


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
            # Exclude specific keys from variation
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

def safe_copy(src, dst):
    try:
        shutil.copy2(src, dst)
        logging.debug(f"Successfully copied {src} to {dst}")
    except Exception as e:
        logging.error(f"Error copying {src} to {dst}: {e}")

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
        return updated_content
        # with open(file_path, 'w') as f:
        #     f.write(updated_content)
        logging.debug(f"Arguments file '{file_path}' updated: replaced '{old_base}' with '{new_base}'.")
    except Exception as e:
        logging.error(f"Failed to update arguments file '{file_path}': {e}")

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

def read_performance_metrics(file_path):
    logging.debug(f"Reading performance metrics from: {file_path}")
    metrics = {}
    with open(file_path, 'r') as file:
        for line in file:
            if ':' in line:
                key, value = line.split(':')
                metrics[key.strip()] = float(value.strip())
                logging.debug(f"Read metric: {key.strip()} = {value.strip()}")
    return metrics

def sensetivity_analysis(basin, max_iterations):
    logging.debug("Starting sensetivity_analysis")
    output_ts_dict = {}
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(message)s",
        filename =f'debug_sensetivity_analysis_{basin}.log',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


    # File paths for input/output files – now using the base folder.
    statesI_file_original = os.path.join(base_folder, 'statesI_original.txt')

    csv_output_file = os.path.join(archive_folder, 'modified_data.csv')
    
    # resj_argument = os.path.join(base_folder, 'arguments.txt')


    
    os.makedirs(archive_folder, exist_ok=True)
    
    for i in range(max_iterations):
        logging.info(f"Iteration {i+1}/{max_iterations}")
        # original_statesI_data = read_statesI(statesI_file_original)
        # modified_statesI_data = vary_float_values(original_statesI_data)
        # for m, n in modified_statesI_data.items():
        #     logging.debug(f"Modified state - {m}: {n}")

        
        # # write_to_csv(csv_output_file, modified_statesI_data, i+1)
        # logging.info(f"Saved modified data for iteration {i+1} to {csv_output_file}")

        # Create a unique evaluation folder for this candidate
        unique_id = uuid.uuid4().hex
        eval_folder = os.path.join(archive_folder, f'eval_{unique_id}')

        # logging.info(f"Modified statesI.txt for iteration {i+1}")
        try:
            logging.debug(f"Creating evaluation folder: {eval_folder}")
            shutil.copytree(folder, eval_folder)
            
            # Copy the resj executable into the evaluation folder
            resj_src = './bin/resj'
            resj_dst = os.path.join(eval_folder, 'resj')
            logging.debug(f"Copying resj executable from {resj_src} to {resj_dst}")
            shutil.copy(resj_src, resj_dst)
            os.chmod(resj_dst, 0o755)  


            # file_path = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"
            # output_directory = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/"
            
            # Modify values by a given percentage
            percentage = 50  # Example percentage
            multiples  = 1
            vars_idx = i % 6
            
            statesI_file = os.path.join(eval_folder, 'statesI_original.txt')
            data_dict, var_dict = get_statesI_dict(statesI_file)
            statesI_randomizer(data_dict, var_dict,percentage, vars_idx, multiples,eval_folder)
            # write_statesI(statesI_file, data_dict)

            output_ts_file_path = os.path.join(eval_folder, 'output.txt')
            # After copying the source folder, update the arguments file within the evaluation folder.
            arguments_file = os.path.join(folder, 'arguments.txt')
            old_path = "$"  
            new_path = eval_folder  # add trailing slash if needed
            new_text =  "./"  # add trailing slash if needed
            updated_content = update_arguments_file(arguments_file, old_path, new_path, new_text)
            with open(os.path.join(new_path, 'arguments.txt'), 'w') as f:
                f.write(updated_content)

            resj_argument = os.path.join(new_path, 'arguments.txt')
            # print('resj_argument', './arguments.txt')
            # print('resj_dst', resj_dst)
            # resj_argument = new_path
            
            # Run the evaluation with the working directory set to eval_folder
            logging.debug("Starting external process resj...")
            # resj_arg = './bin/resj'
            # Now execute the process only after confirming the previous steps completed.
            result = subprocess.run(['./resj', './arguments.txt'],
                                    cwd=eval_folder + "/",
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE,
                                    check=True)
            logging.debug(f"Process finished with output: {result.stdout.decode().strip()}")
            if result.returncode == 0:
                    # Read performance metrics from the evaluation folder
                    metrics_path = os.path.join(eval_folder, 'PerformanceMetricsO.txt')
                    logging.debug(f"Reading performance metrics from: {metrics_path}")
                    metrics = read_performance_metrics(metrics_path)
                    logging.debug(f"Metrics read: {metrics}")

                    # Record the metrics for this iteration (each key becomes a column)
                    output_ts_dict[str(i)] = metrics

                    # Option 1: If you want to keep the performance metrics separate,
                    # simply write the output_ts_dict later (as JSON, CSV, etc.)

                    # Option 2: Merge with the modified states data so that each iteration’s CSV row
                    # contains both the state values and performance metrics
                    combined_data = data_dict  # copy the original modified states
                    combined_data.update(metrics)                 # add the performance metrics
                    logging.debug(f"Combined row data for iteration {i+1}: {combined_data}")
                    write_to_csv(csv_output_file, combined_data, i+1)
                    logging.debug(f"Objectives: RMSE={metrics.get('Root Mean Square Error (RMSE)', float('inf'))}, Max={metrics.get('Max', float('inf'))}, Min={metrics.get('Min', float('inf'))}")
    
                    # Archive the evaluation folder or clean up as necessary.
                    # Uncomment the following line to delete the evaluation folder after processing.
                    # shutil.rmtree(eval_folder)
                    logging.debug(f"Evaluation folder for iteration {i+1} located at: {eval_folder}")
                    statesI_file = os.path.join(eval_folder, 'statesI.txt')
                    statesO_file = os.path.join(eval_folder, 'statesO.txt')

                               
                    
                    # Wait up to 30 seconds for output.txt to be created, checking every 1 second.
                    wait_time = 2
                    poll_interval = 1
                    elapsed = 0
                    while not os.path.exists(output_ts_file_path) and elapsed < wait_time:
                        time.sleep(poll_interval)
                        elapsed += poll_interval
                    
                    if not os.path.exists(output_ts_file_path):
                        logging.error(f"Output file {output_ts_file_path} not found after waiting {wait_time} seconds!")
                    else:
                        safe_copy(output_ts_file_path, os.path.join(archive_folder, f'output_{i+1}.txt'))
                        safe_copy(statesI_file, os.path.join(archive_folder, f'statesI_{i+1}.txt'))
                        safe_copy(statesO_file, os.path.join(archive_folder, f'stateO_{i+1}.txt'))
                        
                    output_ts_file = os.path.join(archive_folder, 'output_timeseries_summary.txt')
                    with open(output_ts_file, 'w') as f:
                        json.dump(output_ts_dict, f, indent=2)
                    logging.info(f"Output timeseries summary written to {output_ts_file}")                       
            else:
                logging.error(f"Process failed in iteration {i+1}")

            
         
        except subprocess.CalledProcessError as e:
            logging.error(f"Process failed: {e}")
        except Exception as e:
            logging.error(f"An error occurred: {e}")
            
    
            # logging.debug(f"Process stdout: {stdout.decode().strip()}")
            # logging.debug(f"Process stderr: {stderr.decode().strip()}")
            
 
        
    logging.info("All sensetivity_analysis iterations completed.")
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

if __name__ == "__main__":
    # basin= 'mmdn6grl'
    basin= 'LRI2res'
    # Define the base folder for input files
    base_folder = f'./testData/{basin}_sensitivity/'  # Adjust this path as needed
    archive_folder = f'./archive_{basin}_sensitivity'
    folder = f'./testData/{basin}_sensitivity/' 

    cleanup_archive(archive_folder)
    sensetivity_analysis(basin, 300)