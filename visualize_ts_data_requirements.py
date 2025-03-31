import os
import re
import json
import pandas as pd
from io import StringIO  

def read_nwsfs_datatype_mapping_text(file_path):
    """
    Reads the text from a file, ignoring lines that start with '#' and returns the filtered text.
    """
    lines = []
    with open(file_path, 'r') as f:
        for line in f:
            if not line.lstrip().startswith('#'):
                lines.append(line)
    return ''.join(lines)

def read_and_convert_nwsfs_datatype_mapping_to_df(file_path):
    """
    Reads non-commented lines from file_path and converts them to a pandas DataFrame.
    Headers: 'DATATYPE', 'DIMENSIONS', "OHD UNIT'S", 'IS MISSING ALLOWED', 'TIME CODE', 'FEWS UNITS'
    """
    text = read_nwsfs_datatype_mapping_text(file_path)
    df = pd.read_csv(StringIO(text), sep='\s+', header=None)
    df.columns = ['DATATYPE', 'DIMENSIONS', "OHD UNIT", 'IS MISSING ALLOWED', 'TIME CODE', 'FEWS UNITS']
    return df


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
import pandas as pd

def process_timeseries_file(file_content):
    # Initialize lists to store the data
    data = []
    
    # Process each line
    for line in file_content.split('\n'):
        # Skip empty lines or lines starting with #
        line = line.strip()
        if not line or line.startswith('#') or 'TIMESTEP'  in line:
            continue
            
        # Skip header and footer lines
        if line.startswith('TIMESERIES')   or line.startswith('TIMESTEP'):
            continue
        if line.startswith('ENDTIMESERIES'):
            break

        # Split the line into parts
        parts = line.split()
        
        if len(parts) >= 5:  # Make sure we have at least the required columns
            input_output = parts[0]
            node = parts[1]
            datatype = parts[2]
            interval = parts[3]
            alias = parts[4]
            
            # Check for comments (anything after #)
            comment = ''
            line_str = ' '.join(parts[5:])  # Join remaining parts
            if '#' in line_str:
                comment = line_str[line_str.index('#')+1:].strip()
            
            # Add to data
            data.append({
                'input_output': input_output,
                'node': node,
                'datatype': datatype,
                'interval': interval,
                'alias': alias,
                'comments': comment
            })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    return df

# Example usage:

if __name__ == "__main__":

   # Define your parameters
    # basin = 'mmdn6grl'  # or any other basin from your testData folder
    basin = 'LRI2res'

    base_folder = f'./testData/{basin}_sequential_ensemble/'
 
    # ts_input_file_path = os.path.join(base_folder, 'ts_original.txt')
    # timeseries_data = extract_timeseries(ts_input_file_path)

    # Paths to the files
    params_file = os.path.join(base_folder,'params.txt')
    output_file = os.path.join(base_folder,'output.txt')
    statesI_file = os.path.join(base_folder,'statesI_from_python.txt')
    nwsfs_datatype_mapping_file = os.path.join(base_folder,'nwsrfs_datatype_mapping_file.txt')
    # Read the file content (replace with actual file path)
    with open(params_file, 'r') as file:
        content = file.read()
    nwsfs_df =read_and_convert_nwsfs_datatype_mapping_to_df(nwsfs_datatype_mapping_file)
    nwsfs_df.rename(columns={'DATATYPE':'datatype'},inplace=True)
    # Process the content
    df = process_timeseries_file(content)
    df_ = df.merge(nwsfs_df, on='datatype', how='left')
    # Display the result
    # print(df_)
    print()
    # print(df[df['input_output'] == 'INPUT'])
    df_1 = df_[df_['input_output'] == 'INPUT'][['node','datatype','interval','DIMENSIONS','OHD UNIT']].apply(lambda x: '_'.join(x), axis=1)
    print(df_1)
    # Optionally save to CSV
    df_1.to_csv(os.path.join(base_folder,'input_time_series_data_requirements.csv'), index=False)