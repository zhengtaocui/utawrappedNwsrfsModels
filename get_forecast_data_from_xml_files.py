import xml.etree.ElementTree as ET
import xmltodict
import pandas as pd
import os
from collections import defaultdict
import glob
from datetime import datetime
import json

def parse_filename(filename):
    """
    Parse filename to extract datetime, location, and parameter information.
    Format: YYYYMMDDHHMM_LOCATIONID_PARAMETERID.xml
    """
    basename = os.path.basename(filename)
    datetime_str = basename[:12]  # YYYYMMDDHHMM
    parts = basename[:-4].split('_')  # Remove .xml and split
    
    forecast_datetime = datetime.strptime(datetime_str, '%Y%m%d%H%M')
    location_id = parts[1]
    parameter_id = parts[2]
    
    return forecast_datetime, location_id, parameter_id

def process_forecast_xml(directory, process_all=True):
    """
    Process XML forecast files and categorize data based on type and parameterId.
    """
    files = glob.glob(os.path.join(directory, '*.xml'))
    files = [f.replace('\\','/') for f in files]
    
    # Modified defaultdict to support three levels of nesting
    categorized_data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    
    print(f"\nProcessing {len(files)} XML files...")
    
    for file in files:
        try:
            # Parse filename for initial metadata
            forecast_datetime, location_id, parameter_id = parse_filename(file)
            print(f"Processing file: {file}")
            
            with open(file, 'r') as xml_file_path:
                xml_dict = xmltodict.parse(xml_file_path.read())
                
                # Extract all series
                series_list = xml_dict.get('TimeSeries', {}).get('series', [])
                if not isinstance(series_list, list):
                    series_list = [series_list]
                
                # Process each series in the file
                for series in series_list:
                    if not series:  # Skip if series is None or empty
                        continue
                        
                    header = series.get('header', {})
                    data_type = header.get('type', 'UNKNOWN')
                    units = header.get('units', 'UNKNOWN')
                    ensemble_id = header.get('ensembleId', 'UNKNOWN')
                    ensemble_member = header.get('ensembleMemberIndex', 'UNKNOWN')
                    station_name = header.get('stationName', 'UNKNOWN')
                    print(f'Processing series - ensemble_member: {ensemble_member}')
                    
                    # Extract time step information
                    time_step = header.get('timeStep', {})
                    time_step_unit = time_step.get('@unit', 'second')
                    time_step_multiplier = int(time_step.get('@multiplier', 3600))
                    
                    # Extract events
                    events = series.get('event', [])
                    if isinstance(events, dict):
                        events = [events]  # Convert single event to list

                    # Process events
                    data = []
                    for event in events:
                        data.append({
                            'time': f"{event.get('@date', '')} {event.get('@time', '')}",
                            'value': float(event.get('@value', 0)),
                            'flag': event.get('@flag', None),
                            'location': location_id,
                            'station_name': station_name,
                            'units': units,
                            'forecast_time': forecast_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                            'ensemble_id': ensemble_id,
                            'ensemble_member': ensemble_member,
                            'parameter': parameter_id
                        })
                    
                    if data:  # Only create DataFrame if we have data
                        # Create DataFrame for this series
                        # Create DataFrame for this series
                        df = pd.DataFrame(data)
                        df['time'] = pd.to_datetime(df['time'])
                        df = df.set_index('time')
                        inferred_freq = pd.infer_freq(df.index)
              
                        if inferred_freq == '6h':
                            # print("Frequency is already 6H, no resampling needed.")
                            df_resampled = df.copy()

       
                        else:
                            # print(f"Frequency is {inferred_freq}, resampling to 6H...")
                            # print("Resampling to 6H frequency...")
                            # df = df.resample('6H').mean()
                            # Resample using a DatetimeIndex (only 'time' is the index so far)
                            df_resampled = df.resample('6h').agg({
                                'value': 'mean',
                                'flag': 'first',
                                'location': 'first',
                                'units': 'first',
                                'ensemble_member': 'first',
                                'forecast_time': 'first',      # Added so that forecast_time is preserved
                                'parameter': 'first'           # Changed from 'parameter_id' to 'parameter'
                            })
            
                            # df_resampled_nferred_freq = pd.infer_freq(df_resampled.index)
                            # print('df_resampled_nferred_freq',df_resampled_nferred_freq)
                        # Create a unique identifier for this forecast
                        df_resampled['forecast_id'] = f"{location_id}_{parameter_id}_{ensemble_member}_{forecast_datetime.strftime('%Y%m%d%H%M')}"
                        df_resampled.reset_index(inplace=True)
                        # Set multi-index using both time and forecast information
                        df_resampled.set_index(['time', 'forecast_time', 'forecast_id', 'ensemble_member'], inplace=True)
                        
                        # Store in categorized data with ensemble_member level
                        categorized_data[data_type][parameter_id][ensemble_member].append(df_resampled)
        except Exception as e:
            print(f"Error processing file {file}: {str(e)}")
            continue

    # Process and save categorized data
    output_data = {}
    forecast_directory = './forecast_data_folder/'
    os.makedirs(forecast_directory, exist_ok=True)
    
    for data_type, parameter_dict in categorized_data.items():
        for parameter_id, ensemble_dict in parameter_dict.items():
            all_dfs = []
            for ensemble_member, df_list in ensemble_dict.items():
                if df_list:
                    try:
                        # Combine all DataFrames for this ensemble member
                        ensemble_df = pd.concat(df_list, axis=0)
                        all_dfs.append(ensemble_df)
                    except Exception as e:
                        print(f"Error concatenating DataFrames for {data_type}-{parameter_id}-{ensemble_member}: {str(e)}")
                        continue
            
            if all_dfs:
                try:
                    # Combine all ensemble DataFrames
                    combined_df = pd.concat(all_dfs, axis=0)
                    combined_df = combined_df.sort_index()
                    
                    # Save to CSV
                    filename = f"{data_type}_{parameter_id}_forecast.csv"
                    filepath = os.path.join(forecast_directory, filename)
                    combined_df.to_csv(filepath)
                    print(f"Saved {filename}")
                    
                    # Store in output dictionary
                    output_data[(data_type, parameter_id)] = combined_df
                    
                    # Create summary file for this forecast set
                    summary_data = {
                        'Type': data_type,
                        'ParameterId': parameter_id,
                        'Locations': combined_df.reset_index()['location'].unique().tolist(),
                        'Station Names': combined_df['station_name'].unique().tolist(),
                        'Parameters': combined_df['parameter'].unique().tolist(),
                        'Ensemble IDs': combined_df['ensemble_id'].unique().tolist(),
                        'Ensemble Members': sorted(combined_df.reset_index()['ensemble_member'].unique().tolist()),
                        'Number of Ensemble Members': len(combined_df.reset_index()['ensemble_member'].unique()),
                        'Forecast Times': sorted(combined_df.reset_index()['forecast_time'].unique().tolist()),
                        'Start Date': combined_df.reset_index()['time'].min().strftime('%Y-%m-%d %H:%M:%S'),
                        'End Date': combined_df.reset_index()['time'].max().strftime('%Y-%m-%d %H:%M:%S'),
                        'Units': combined_df['units'].iloc[0],
                        'Time Step': {
                            'Unit': time_step_unit,
                            'Multiplier': time_step_multiplier
                        },
                        'Data Statistics': {
                            'Min Value': float(combined_df['value'].min()),
                            'Max Value': float(combined_df['value'].max()),
                            'Mean Value': float(combined_df['value'].mean()),
                            'Total Timestamps': len(combined_df.reset_index()['time'].unique()),
                            'Total Data Points': len(combined_df)
                        }
                    }
                    
                    # Save summary to JSON
                    summary_filename = f"{data_type}_{parameter_id}_summary.json"
                    with open(os.path.join(forecast_directory, summary_filename), 'w') as f:
                        json.dump(summary_data, f, default=str, indent=4)
                except Exception as e:
                    print(f"Error processing combined data for {data_type}-{parameter_id}: {str(e)}")
                    continue
    
    return output_data

if __name__ == "__main__":
    directory = '/data/rgeressu/rgeressu/Forecast/fews_sas/sa_hefs/Export/hefs/'
    output_data = process_forecast_xml(directory)
    
    if output_data:
        print("\nProcessing complete. Check the 'forecast_data_folder' directory for:")
        print("1. Individual CSV files for each type and parameter combination")
        print("2. Summary JSON files with forecast metadata")

