from collections import defaultdict
import pandas as pd
import json
from pathlib import Path
import re
from datetime import datetime, timedelta
import random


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
def extract_and_save_timeseries(file_path, output_dir):
    """
    Extracts timeseries data and saves it as:
    1. JSON metadata file
    2. CSV file with time-indexed DataFrame
    
    Args:
        file_path (str): Path to input timeseries file
        output_dir (str): Directory to save output files
    
    Returns:
        tuple: (metadata dict, pandas DataFrame)
    """
    # Create output directory if it doesn't exist
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Extract data using original function
    num_timeseries, timeseries = extract_timeseries(file_path)
    
    # Prepare metadata
    metadata = {
        'num_timeseries': num_timeseries,
        'series': []
    }
    
    # Prepare DataFrame data
    df_data = defaultdict(list)
    timestamps = set()
    
    # Process each timeseries
    for ts in timeseries:
        # Add to metadata
        series_meta = {
            'name': ts['name'],
            'type': ts['type'],
            'interval': ts['interval'],
            'num_points': ts['num_points'],
            'measurement': ts['measurement'],
            'unit': ts['unit']
        }
        metadata['series'].append(series_meta)
        
        # Add to DataFrame data
        column_name = f"{ts['name']}_{ts['type']}"
        for value, date_time in ts['data']:
            timestamps.add(date_time)
            df_data[column_name].append((date_time, value))
    
    # Create DataFrame
    timestamps = sorted(list(timestamps))
    df = pd.DataFrame(index=timestamps)
    
    # Fill DataFrame with values
    for column_name, data in df_data.items():
        temp_dict = dict(data)
        df[column_name] = df.index.map(lambda x: temp_dict.get(x, None))
    
    # Convert index to datetime
    df.index = pd.to_datetime(df.index, format='%Y%m%d%H')
    df.index.name = 'timestamp'
    
    # Save files
    base_name = Path(file_path).stem
    metadata_file = output_dir / f"{base_name}_metadata.json"
    csv_file = output_dir / f"{base_name}_data.csv"
    
    # Save metadata as JSON
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=4)
    
    # Save DataFrame as CSV
    df.to_csv(csv_file)
    
    print(f"Metadata saved to: {metadata_file}")
    print(f"Data saved to: {csv_file}")
    
    return metadata, df
def reconstruct_timeseries_file(metadata_file, csv_file, output_file):
    """
    Reconstructs original timeseries text file format from metadata JSON and CSV files.
    
    Args:
        metadata_file (str): Path to the JSON metadata file
        csv_file (str): Path to the CSV file containing the timeseries data
        output_file (str): Path where the reconstructed file will be saved
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Read metadata
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        # Read DataFrame
        df = pd.read_csv(csv_file, index_col='timestamp', parse_dates=True)
        
        # Write reconstructed file
        with open(output_file, 'w') as f:
            # Write number of timeseries
            f.write(f"{metadata['num_timeseries']}\n")
            
            # Process each series
            for series in metadata['series']:
                # Construct column name as used in CSV
                column_name = f"{series['name']}_{series['type']}"
                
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
                    # Convert timestamp to original format (YYYYMMDDHH)
                    date_str = timestamp.strftime('%Y%m%d%H')
                    f.write(f"{value:.6f} {date_str}\n")
        
        print(f"Successfully reconstructed timeseries file: {output_file}")
        return True
        
    except Exception as e:
        print(f"Error reconstructing timeseries file: {str(e)}")
        return False
def extract_and_save_ensemble_timeseries(file_path, output_dir, num_ensembles, random_min, random_max):
    """
    Extracts timeseries data, creates ensembles by adding random numbers, and saves:
    1. JSON metadata file
    2. CSV file with time-indexed DataFrame including all ensembles
    
    Args:
        file_path (str): Path to input timeseries file
        output_dir (str): Directory to save output files
        num_ensembles (int): Number of ensemble members to generate
        random_min (float): Minimum value for random addition
        random_max (float): Maximum value for random addition
    
    Returns:
        tuple: (metadata dict, pandas DataFrame)
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Extract original data
    num_timeseries, timeseries = extract_timeseries(file_path)
    
    # Prepare metadata with ensemble information
    metadata = {
        'num_timeseries': num_timeseries,
        'num_ensembles': num_ensembles,
        'random_range': {'min': random_min, 'max': random_max},
        'series': []
    }
    
    # Prepare DataFrame data
    df_data = defaultdict(list)
    timestamps = set()
    
    # Process each timeseries
    for ts in timeseries:
        # Add to metadata
        series_meta = {
            'name': ts['name'],
            'type': ts['type'],
            'interval': ts['interval'],
            'num_points': ts['num_points'],
            'measurement': ts['measurement'],
            'unit': ts['unit']
        }
        metadata['series'].append(series_meta)
        
        # Add original and ensemble data
        base_name = f"{ts['name']}_{ts['type']}"
        
        # Store original data
        for value, date_time in ts['data']:
            timestamps.add(date_time)
            df_data[f"{base_name}_original"].append((date_time, value))
            
            # Generate ensemble members
            for i in range(num_ensembles):
                random_add = random.uniform(random_min, random_max)
                ensemble_value = value + random_add
                df_data[f"{base_name}_ensemble_{i}"].append((date_time, ensemble_value))
    
    # Create DataFrame
    timestamps = sorted(list(timestamps))
    df = pd.DataFrame(index=timestamps)
    
    # Fill DataFrame with values
    for column_name, data in df_data.items():
        temp_dict = dict(data)
        df[column_name] = df.index.map(lambda x: temp_dict.get(x, None))
    
    # Convert index to datetime
    df.index = pd.to_datetime(df.index, format='%Y%m%d%H')
    df.index.name = 'timestamp'
    
    # Save files
    base_name = Path(file_path).stem
    metadata_file = output_dir / f"{base_name}_ensemble_metadata.json"
    csv_file = output_dir / f"{base_name}_ensemble_data.csv"
    
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=4)
    
    df.to_csv(csv_file)
    
    print(f"Metadata saved to: {metadata_file}")
    print(f"Ensemble data saved to: {csv_file}")
    
    return metadata, df

def reconstruct_ensemble_timeseries_files(metadata_file, csv_file, output_dir):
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
        for ensemble_idx in range(metadata['num_ensembles']):
            output_file = output_dir / f"ensemble_{ensemble_idx}.txt"
            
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

# Usage example
if __name__ == "__main__":
    input_file = r'./testData/mmdn6grl/ts.txt'
    output_dir = r'./testData/mmdn6grl/ensemble_processed'
    
    # Generate ensemble data
    metadata, df = extract_and_save_ensemble_timeseries(
        file_path=input_file,
        output_dir=output_dir,
        num_ensembles=10,  # Create 10 ensemble members
        random_min=-0.5,   # Random range minimum
        random_max=0.5     # Random range maximum
    )
    
    # Print sample of the results
    print("\nEnsemble DataFrame head:")
    print(df.head())
    
    # Reconstruct ensemble files
    ensemble_output_dir = r'./testData/mmdn6grl/ensemble_reconstructed'
    ensemble_files = reconstruct_ensemble_timeseries_files(
        metadata_file=f"{output_dir}/ts_ensemble_metadata.json",
        csv_file=f"{output_dir}/ts_ensemble_data.csv",
        output_dir=ensemble_output_dir
    )
    
    # Verify first ensemble file
    if ensemble_files:
        print("\nFirst few lines of first ensemble file:")
        with open(ensemble_files[0], 'r') as f:
            print(f.read(500))
# # Usage example
# if __name__ == "__main__":
#     input_file = r'./testData/mmdn6grl/ts.txt'
#     output_dir = r'./testData/mmdn6grl/processed'
    
#     metadata, df = extract_and_save_timeseries(input_file, output_dir)
    
#     # Print sample of the results
#     print("\nMetadata sample:")
#     print(json.dumps(metadata, indent=2)[:500] + "...")
    
#     print("\nDataFrame head:")
#     print(df.head())


# # Usage example
# if __name__ == "__main__":
#     base_dir = r'./testData/mmdn6grl/processed'
#     base_name = 'ts'
    
#     metadata_file = f"{base_dir}/{base_name}_metadata.json"
#     csv_file = f"{base_dir}/{base_name}_data.csv"
#     output_file = f"{base_dir}/{base_name}_reconstructed.txt"
    
#     success = reconstruct_timeseries_file(metadata_file, csv_file, output_file)
    
#     if success:
#         # Verify by reading first few lines
#         print("\nFirst few lines of reconstructed file:")
#         with open(output_file, 'r') as f:
#             print(f.read(500))