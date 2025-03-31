import multiprocessing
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
from platypus import ProcessPoolEvaluator
import uuid
import logging

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt='%Y-%m-%d %H:%M:%S',
    filename="debug_MOEA.log",       # logs will be saved to debug.log in the current directory
    filemode="w"                # overwrite the file each time; use "a" to append
)

def read_variable_bounds(csv_file):
    bounds = []
    with open(csv_file, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lower = float(row["lower"])
            upper = float(row["upper"])
            bounds.append(Real(lower, upper))
    return bounds


def generate_params_file(template_path, output_path, variables):
    logging.debug(f"Generating params file from template: {template_path} to {output_path}")
    with open(template_path, 'r') as template_file:
        template_content = template_file.read()
    # Replace placeholders with actual values
    for i, value in enumerate(variables, start=1):
        placeholder = f'{{var{i}}}'
        template_content = template_content.replace(placeholder, str(round(value,2)))
        logging.debug(f"Replaced {placeholder} with {round(value,2)}")
    # Write the new content to the output file
    with open(output_path, 'w') as output_file:
        output_file.write(template_content)
    logging.debug("Params file generated successfully.")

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

def safe_copy(src, dst):
    try:
        shutil.copy2(src, dst)
        logging.debug(f"Successfully copied {src} to {dst}")
    except FileNotFoundError:
        logging.warning(f"{src} not found. Skipping copy operation.")
    except PermissionError:
        logging.error(f"Permission denied when trying to copy {src}.")
    except Exception as e:
        logging.error(f"Unexpected error while copying {src} to {dst}: {e}")
def update_arguments_file(file_path, old_base, new_base):
    """
    Updates the file paths in the given arguments file by replacing occurrences of old_base with new_base.
    
    Parameters:
      file_path (str): Path to the arguments.txt file.
      old_base (str): The file path portion to replace.
      new_base (str): The new file path portion.
    """
    import logging
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        updated_content = content.replace(old_base, new_base)
        with open(file_path, 'w') as f:
            f.write(updated_content)
        logging.debug(f"Arguments file '{file_path}' updated: replaced '{old_base}' with '{new_base}'.")
    except Exception as e:
        logging.error(f"Failed to update arguments file '{file_path}': {e}")

def write_final_solutions_csv(filename, solutions):
    # Assuming each solution contains 52 variables and 3 objectives.
    fieldnames = ['Iteration'] + [f'var{i}' for i in range(1, len(solutions[0].variables)+1)] + ['Objective1', 'Objective2', 'Objective3']
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for i, solution in enumerate(solutions, start=1):
            row = {'Iteration': i}
            for j, value in enumerate(solution.variables, start=1):
                row[f'var{j}'] = value
            row['Objective1'] = solution.objectives[0]
            row['Objective2'] = solution.objectives[1]
            row['Objective3'] = solution.objectives[2]
            # print('row:', row)
            writer.writerow(row)
    logging.debug(f"Final solutions written to CSV file: {filename}")
    
def run_evaluation(vars, eval_folder, resj_argument, performance_summary_file_path):
    logging.debug(f"Running evaluation in folder: {eval_folder}")
    # Generate a new params.txt file with the decision variables
    params_template_in_eval = os.path.join(folder, params_template_path)
    params_output_in_eval = os.path.join(eval_folder, 'params.txt')
    generate_params_file(params_template_in_eval, params_output_in_eval, vars)
    
    logging.debug("Starting external process resj...")
    process = subprocess.Popen(['./resj', './arguments.txt'], 
                               cwd=eval_folder, 
                               stdout=subprocess.PIPE, 
                               stderr=subprocess.PIPE)
    
    stdout, stderr = process.communicate()
    logging.debug(f"Process finished with return code: {process.returncode}")
    logging.debug(f"Process stdout: {stdout.decode().strip()}")
    logging.debug(f"Process stderr: {stderr.decode().strip()}")
        
    # the following line will be problematic if the resj executable outputs to stderr
    # make sure to remove any debug outputs from the resj executable
    if process.returncode == 0:
        metrics_path = os.path.join(eval_folder, performance_summary_file_path)
        print('metrics_path:', metrics_path)
        metrics = read_performance_metrics(metrics_path)
        # print('metrics:', metrics)
        objective1 = metrics.get('Root Mean Square Error (RMSE)', float('inf'))
        objective2 = metrics.get('Max', float('inf'))
        objective3 = metrics.get('Min', float('inf'))
        logging.debug(f"Objectives: RMSE={objective1}, Max={objective2}, Min={objective3}")
        return [objective1, objective2, objective3]
    else:
        logging.error("External process failed, returning infinite objectives.")
        return [float('inf'), float('inf'), float('inf')]

def evaluate(vars):
    logging.debug(f"Evaluating candidate solution with variables: {vars}")
    # Create a unique folder name for this evaluation by appending a UUID
    unique_id = uuid.uuid4().hex
    eval_folder = os.path.join(archive_folder, f'eval_{multiprocessing.current_process().name}_{unique_id}')
    logging.debug(f"Creating evaluation folder: {eval_folder}")
    
    # Copy the entire folder to the unique evaluation folder
    logging.debug(f"Copying folder {folder} to {eval_folder}")
    shutil.copytree(folder, eval_folder)
    
    # Copy the resj executable to the evaluation folder
    resj_src = './bin/resj'
    resj_dst = os.path.join(eval_folder, 'resj')
    logging.debug(f"Copying resj executable from {resj_src} to {resj_dst}")
    shutil.copy(resj_src, resj_dst)
    
    # Run the evaluation
    result = run_evaluation(
        vars,
        eval_folder,
        'arguments.txt',
        'PerformanceMetricsO.txt'
    )
    
    # Clean up the evaluation folder
    logging.debug(f"Cleaning up evaluation folder: {eval_folder}")
    shutil.rmtree(eval_folder)
    logging.debug(f"Evaluation result: {result}")
    return result
def MOEA_analysis(basin, max_iterations, num_processors):
    logging.debug("Starting MOEA analysis...")
    # Define the problem
    num_vars = len(variable_bounds)
    problem = Problem(num_vars, 3)
    problem.types[:] = variable_bounds 
    problem.function = evaluate

    # Choose an algorithm
    algorithm = NSGAII(problem)

    logging.debug("Using ProcessPoolEvaluator for multiprocessing.")
    # Run the optimization using multiprocessing
    with ProcessPoolEvaluator(num_processors) as evaluator:
        algorithm.evaluator = evaluator
        algorithm.run(max_iterations)
    
    # Process the results
    output_ts_dict = {}
    for i, solution in enumerate(algorithm.result):
        logging.info(f"Iteration {i+1}/{max_iterations}")
        logging.info(f"Objectives: {solution.objectives}")
        logging.info(f"Variables: {solution.variables}")
    
    # Write the candidate solutions and objectives to a CSV file
    final_csv_file = os.path.join(archive_folder, "final_solutions.csv")
    write_final_solutions_csv(final_csv_file, algorithm.result)
    
    logging.debug("MOEA analysis completed.")

if __name__ == "__main__":
    basin = 'mmdn6grl'
    # basin = 'LRI2res'
    logging.debug("Starting main routine.")
    # all manipulated files (e.g., arguments.txt, ts.txt, statesI.txt, statesO.txt, output.txt) will be archived to a separate folder
    archive_folder = f'./archive_{basin}_MOEA'
    folder = f'./testData/{basin}_MOEA/'
    # Ensure the archive folder exists
    os.makedirs(archive_folder, exist_ok=True)
    logging.debug(f"Archive folder ensured at: {archive_folder}")
        
    resj_argument = folder + 'arguments.txt'
    input_args_file = folder + 'original_arguments.txt'
    output_args_file = folder + 'arguments.txt'

    statesI_file_original = folder + 'statesI_original.txt'
    statesI_file = folder + 'statesI.txt'
    statesO_file = folder + 'statesO.txt'
    output_ts_file_path = folder + 'output.txt'
    
    input_ts_file_path = folder + 'ts_original.txt'
    model_input_ts_file_path = folder + 'ts.txt'
    
    output_timeseries_summary =  folder + 'output_timeseries_summary.txt'

    csv_output_file = folder + 'modified_data.csv'
   
    performance_summary_file_path = folder + 'PerformanceMetricsO.txt'
    params_output_path = folder + 'params.txt'

    max_iterations = 12  # the number of different simulations
    num_processors = 4  # number of processors to use
        
    model_select = 4
    
    if model_select == 0:
         params_template_path = 'params_template_rbf_firo.txt'
         variable_bounds = read_variable_bounds("bounds_rbf_firo.csv")
    elif model_select == 1:
        params_template_path =  'params_template_release.txt'
        variable_bounds = read_variable_bounds("bounds_release.csv")
    elif model_select == 2:
        params_template_path =  'params_template_set_elevation.txt'
        variable_bounds = read_variable_bounds("bounds_setElevation.csv")
    elif model_select == 3:
        params_template_path = 'params_template_withdrawal.txt'
        variable_bounds = read_variable_bounds("bounds_withdrawal.csv")
    elif model_select == 4:
        params_template_path = 'params_template_all.txt'
        variable_bounds = read_variable_bounds("bounds_all.csv")
    
    # For this run, we use MOEA_analysis
    MOEA_analysis(basin, max_iterations, num_processors)
    logging.debug("Main routine finished.")