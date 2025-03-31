


import xml.etree.ElementTree as ET
import xmltodict
import copy
import pandas as pd
import seaborn as sns
import numpy as np
import json
import os
from collections import defaultdict

import glob
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
# from sklearn.metrics import r2_score


# def read_nodes_to_calibrate(directory):
#     # Load the list from the JSON file
#     with open(directory + 'original_Nodes_to_be_calibrated.json', 'r') as file:
#         Nodes_to_be_calibrated = json.load(file)
#     with open(directory + 'original_calibration_link.json', 'r') as file:
#         calibration_link = json.load(file)
        
#     return Nodes_to_be_calibrated,calibration_link



def concatenate_timeseries(directory, process_all=True):
    """
    Process XML timeseries files and categorize data based on type and parameterId.
    
    Args:
        directory (str): Directory containing XML files
        process_all (bool): If True, process all files (default: True)
    
    Returns:
        dict: Dictionary containing DataFrames categorized by type and parameterId
    # """
    # files = glob.glob(os.path.join(directory, '*.xml'))
    files = glob.glob(os.path.join(directory, '*.QIN.xml'))
    files = [f.replace('\\','/') for f in files]
    
    # Dictionary to store DataFrames by category
    categorized_data = defaultdict(lambda: defaultdict(list))
    
    print(f"\nProcessing {len(files)} XML files...")
    
    for file in files:
        node = os.path.basename(file).split('.')[0]
        print(f"Processing file: {file}")
        print(f"Node: {node}")

        try:
            with open(file, 'r') as xml_file_path:
                xml_dict = xmltodict.parse(xml_file_path.read())
                
                # Extract header information
                header = xml_dict['TimeSeries']['series']['header']
                data_type = header.get('type', 'UNKNOWN')
                parameter_id = header.get('parameterId', 'UNKNOWN')
                location_id = header.get('locationId', 'UNKNOWN')
                units = header.get('units', 'UNKNOWN')

                events = xml_dict['TimeSeries']['series']['event']
                # Handle both single event and multiple events
                if isinstance(events, dict):
                    events = [events]

                # Process events
                data = []
                for event in events:
                    data.append({
                        'time': f"{event['@date']} {event['@time']}",
                        'value': float(event['@value']),
                        'flag': event.get('@flag', None),
                        'location': location_id,
                        'units': units
                    })
                
                # Create DataFrame for this file
                df = pd.DataFrame(data)
                df['time'] = pd.to_datetime(df['time'])
                df.set_index('time', inplace=True)
                
                # Resample to 6h intervals
                df_resampled = df.resample('6h').agg({
                    'value': 'mean',
                    'flag': 'first',
                    'location': 'first',
                    'units': 'first'
                })
                
                # Store in categorized data
                categorized_data[data_type][parameter_id].append(df_resampled)
                
        except Exception as e:
            print(f"Error processing file {file}: {str(e)}")
            continue

    # Process and save categorized data
    output_data = {}
    special_directory = './observed_data_folder/'
    os.makedirs(special_directory, exist_ok=True)
    
    for data_type, parameter_dict in categorized_data.items():
        for parameter_id, df_list in parameter_dict.items():
            if df_list:
                # Combine all DataFrames for this category
                combined_df = pd.concat(df_list)
                combined_df = combined_df.sort_index()
                
                # Remove duplicates
                combined_df = combined_df.reset_index().drop_duplicates(
                    subset=['time', 'location'], 
                    keep='last'
                ).set_index('time')
                
                # Save to CSV
                filename = f"{data_type}_{parameter_id}.csv"
                filepath = os.path.join(special_directory, filename)
                combined_df.to_csv(filepath)
                print(f"Saved {filename}")
                
                # Store in output dictionary
                output_data[(data_type, parameter_id)] = combined_df
                
                # Create visualization
                plt.figure(figsize=(12, 6))
                for location in combined_df['location'].unique():
                    location_data = combined_df[combined_df['location'] == location]
                    plt.plot(location_data.index, location_data['value'], 
                           label=f"{location}")
                
                plt.title(f"{data_type} - {parameter_id}")
                plt.ylabel(combined_df['units'].iloc[0])
                plt.xlabel('Time')
                plt.legend()
                plt.xticks(rotation=45)
                plt.tight_layout()
                plt.savefig(os.path.join(special_directory, 
                                       f"{data_type}_{parameter_id}_plot.png"))
                plt.close()
    
    # Create summary file
    summary_data = []
    for (data_type, parameter_id), df in output_data.items():
        summary_data.append({
            'Type': data_type,
            'ParameterId': parameter_id,
            'Start Date': df.index.min(),
            'End Date': df.index.max(),
            'Number of Locations': df['location'].nunique(),
            'Total Records': len(df),
            'Units': df['units'].iloc[0]
        })
    
    summary_df = pd.DataFrame(summary_data)
    summary_df.to_csv(os.path.join(special_directory, 'data_summary.csv'), 
                     index=False)
    
    return output_data

def identify_data_patterns(directory):
    """
    Identifies all relevant XML patterns in the specified directory.
    
    Common patterns include:
    - *QIN.xml: Inflow
    - *QOUT.xml: Outflow
    - *ELEV.xml: Elevation
    - *STOR.xml: Storage
    - *GATE.xml: Gate operations
    
    Args:
        directory (str): Directory containing XML files
        
    Returns:
        dict: Dictionary with pattern types and their file counts
    """
    # Get all XML files
    # all_files = glob.glob(os.path.join(directory, '*.xml'))
    # all_files = [f.replace('\\', '/') for f in all_files]
    all_files = glob.glob(os.path.join(directory, '*.xml'))

    # Initialize pattern storage
    patterns = defaultdict(list)
    pattern_counts = defaultdict(int)
    
    # Common suffixes to look for
    known_types = {
        'QIN': 'Inflow',
        'RQOT': 'Outflow',
        'ELEV': 'Elevation',
        'STOR': 'Storage',
        'GATE': 'Gate Operations',
        'TEMP': 'Temperature',
        'PRECIP': 'Precipitation',
        'STAGE': 'Stage',
        'REL': 'Release'
    }
    
    print(f"\nAnalyzing XML files in: {directory}")
    print("=" * 50)
    
    # Analyze each file
    for file_path in all_files:
        filename = os.path.basename(file_path)
        
        # Try to identify the type from the filename
        identified = False
        # for type_suffix, description in known_types.items():
        for type_suffix, description in known_types.items()[0:1]:
            if type_suffix in filename.upper():
                pattern_key = f"*{type_suffix}.xml"
                patterns[pattern_key].append(filename)
                pattern_counts[pattern_key] += 1
                identified = True
                break
        
        # If not identified, group under 'OTHER'
        if not identified:
            patterns['OTHER'].append(filename)
            pattern_counts['OTHER'] += 1
    
    # Print summary
    print("\nIdentified Data Patterns:")
    print("-" * 30)
    total_files = 0
    
    for pattern, count in pattern_counts.items():
        if pattern != 'OTHER':
            type_name = next((desc for suffix, desc in known_types.items() 
                            if suffix in pattern.upper()), 'Unknown')
            print(f"{pattern:<15} : {count:>4} files  ({type_name})")
            total_files += count
    
    if pattern_counts['OTHER'] > 0:
        print(f"{'OTHER':<15} : {pattern_counts['OTHER']:>4} files")
        total_files += pattern_counts['OTHER']
    
    print("-" * 30)
    print(f"Total XML files: {total_files}")
    
    # Print example files for each pattern
    print("\nExample files for each pattern:")
    print("-" * 30)
    for pattern, files in patterns.items():
        if files:
            print(f"\n{pattern}:")
            # Print first 3 examples
            for example in files[:3]:
                print(f"  - {example}")
    
    return patterns, pattern_counts

def main():
    directory = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/Import/pixml/general/'
    
    print("Processing all data types...")
    output_data = concatenate_timeseries(directory)
    
    if output_data:
        print("\nProcessing complete. Check the 'observed_data_folder' directory for:")
        print("1. Individual CSV files for each type and parameter combination")
        print("2. Visualization plots")
        print("3. Data summary file")
    else:
        print("No data was processed. Check your input files.")

if __name__ == "__main__":
    main()





