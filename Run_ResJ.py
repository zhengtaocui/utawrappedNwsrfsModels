import re
import subprocess
import shutil
import os

archive_folder = r'./testData/archive/'

# Ensure the archive folder exists
os.makedirs(archive_folder, exist_ok=True)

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

# Example usage
input_file = r'./testData/mmdn6grl/original_arguments.txt'
output_file = r'./testData/mmdn6grl/arguments.txt'
resj_argument = './testData/mmdn6grl/arguments.txt'

max_iterations = 3

for i in range(max_iterations):
    days_to_add = (i+1)*0  # Change this to the number of days you want to add

    # Always use the original input file
    increment_julian_days(input_file, output_file, days_to_add)
    
    # Run your external process here
    process = subprocess.Popen(['./bin/resj', resj_argument], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for the process to complete
    stdout, stderr = process.communicate()
    print(stdout)
    print(stderr)

    # Check if the process was successful
    if process.returncode == 0:
        print(f"Process for iteration {i} completed successfully")
        
        # Copy stateO.txt to the archive folder
        source_file = './testData/mmdn6grl/statesO.txt'  # Adjust this path if necessary
        destination_file = os.path.join(archive_folder, f'stateO_{i}.txt')
        
        try:
            shutil.copy2(source_file, destination_file)
            print(f"Successfully copied {source_file} to {destination_file}")
        except FileNotFoundError:
            print(f"Warning: {source_file} not found. Skipping copy operation.")
        except PermissionError:
            print(f"Error: Permission denied when trying to copy {source_file}.")
        except Exception as e:
            print(f"An unexpected error occurred while copying the file: {e}")
    else:
        print(f"Process for iteration {i} failed with error: {stderr.decode()}")
        break  # Stop the loop if the process fails

print("Processing completed.")