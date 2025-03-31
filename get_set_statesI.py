import os
import random
import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import glob
import json
from io import StringIO  

def load_timeseries_data(observed_path, location):
    """
    Loads observed and forecast CSV files and returns dataframes.
    """
    df_observed = pd.read_csv(observed_path)
    df_observed['time'] = pd.to_datetime(df_observed['time'])
    # Use only the time column and the desired location.
    df_observed = df_observed[['time', location]].rename(columns={location: 'value'})
    df_observed.set_index('time', inplace=True)  # added: set time as index
    
    return df_observed


def process_from_datatype_pair(location, datatype,interval,measurement,unit, observed_files,  window_days=15, history_days=15, start_date=None, end_date=None):
    """
    Loads the CSV files for a location/datatype pair and processes the rolling forecast.
    """
    # Pick first matching file from the list.
    observed_path = observed_files[0]
 
    
    df_observed  = load_timeseries_data(observed_path, location)
    
    start_date = pd.to_datetime(start_date)  # added: convert start_date to datetime
    result = df_observed.loc[start_date,'value']
    # print(f"Metadata for {location} ({datatype}):", ts_metadata)
    # ts_metadata = {'data':ts_metadata,'datatype':datatype, 'interval':interval,'measurement':measurement,'unit': unit}
    return result

def fine_observed_values_at_time(data,timeModifier, start_date, end_date, window, history):
    """
    Iterates over search patterns, processes each location/datatype pair, and concatenates results.
    """
    # remember to remove the following; it is only for test
    search_patterns = ['TEST_QIN_6_L_M', 'GETT2_QIN_6_V_M3']
    search_patterns = data.values().to_list()
    # match_datatypes = {'QIN': 'SQIN', 'PELV': 'PELE'}
    # forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
    observed_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_observed_data_folder'
    
    all_results = []
    location_ts_metadata = {}
    for pattern in search_patterns:
        print(f"Processing search pattern: {pattern}")
        # Pattern example: "BLNT2_QIN"
        location, obs_datatype,interval,measurement,unit = pattern.split('_')
 
        
        # Search for files
        observed_pattern = f"{observed_folder}/processed_instantaneous_{obs_datatype}.csv"
        
        observed_files = glob.glob(observed_pattern)
 
        
 
        
        res = process_from_datatype_pair(location, obs_datatype,interval,measurement,unit, observed_files, 
                                         window_days=window,
                                         history_days=history,
                                         start_date=start_date,
                                         end_date=end_date)
        if res is not None:
            all_results.append(res)
            location_ts_metadata[location] = ts_metadata
    
    if all_results:
        final_result = pd.concat(all_results, ignore_index=True)
        print("Analysis complete from concatenate_observed_and_forecast_timeseries")
        return final_result, location_ts_metadata
    else:
        print("No results to process.")
        return None
def parse_state_value(val):
    """Convert string value from states file to appropriate numeric type."""
    try:
        if '.' in val:
            return float(val)
        else:
            return int(val)
    except ValueError:
        return val

def read_states_file(file_path):
    """Read states file and return dictionary of key-value pairs."""
    data_dict = {}
    
    if not os.path.exists(file_path):
        print("File not found:", file_path)
        return data_dict
        
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                data_dict[key] = parse_state_value(value)
                
    return data_dict

def extract_location_datatype(key):
    """Extract location and datatype from a state key."""
    parts = key.split('_')
    location = parts[0]
    datatype = parts[1]
    return location, datatype

def print_state_values(states_dict, keys, time_label=""):
    """Print location, datatype and value for given keys."""
    print(f"\n{time_label} values:")
    print("-" * (len(time_label) + 8))
    for key in keys:
        base_key = key.replace(' TIME-1', '') if ' TIME-1' in key else key
        location, datatype = extract_location_datatype(base_key)
        value = states_dict.get(key)
        print(f"Location: {location}, Datatype: {datatype}, Value: {value}")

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

if __name__ == "__main__":

    nwsfs_datatype_mapping_file = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/nwsrfs_datatype_mapping_file.txt'
    nwsfs_datatype_mapping_df = read_and_convert_nwsfs_datatype_mapping_to_df(nwsfs_datatype_mapping_file)
    
    data_needed = {
        "RESERVOIR_BLN_INITIALPOOL": "BLN_PELV",
        "RESERVOIR_GGL_INITIALPOOL": "GGL_PELV",
        "RESERVOIR_GNG_INITIALPOOL": "GNG_PELV",
        "RESERVOIR_PCT_INITIALPOOL": "PCT_PELV",
        "RESERVOIR_STI_INITIALPOOL": "STI_PELV",
        'RESERVOIR_BLN_INITIALINFLOW': 'BLN_SQIN',
        'RESERVOIR_GGL_INITIALINFLOW': 'GGL_SQIN',
        'RESERVOIR_GNG_INITIALINFLOW': 'GNG_SQIN',
        'RESERVOIR_PCT_INITIALINFLOW': 'PCT_SQIN',
        'RESERVOIR_STI_INITIALINFLOW': 'STI_SQIN',
        'RESERVOIR_BLN_INITIALRELEASE': 'BLN_RQOT',
        'RESERVOIR_GGL_INITIALRELEASE': 'GGL_RQOT',
        'RESERVOIR_GNG_INITIALRELEASE': 'GNG_RQOT',
        'RESERVOIR_PCT_INITIALRELEASE': 'PCT_RQOT',
        'RESERVOIR_STI_INITIALRELEASE': 'STI_RQOT',
        'RESERVOIR_BLN_INITIALWITHDRAW': 'BLN_WITHDRAW',
        'RESERVOIR_GGL_INITIALWITHDRAW': 'GGL_WITHDRAW',
        'RESERVOIR_GNG_INITIALWITHDRAW': 'GNG_WITHDRAW',
        'RESERVOIR_PCT_INITIALWITHDRAW': 'PCT_WITHDRAW',
        'RESERVOIR_STI_INITIALWITHDRAW': 'STI_WITHDRAW',
        'RESERVOIR_BLN_PREVIOUSINFLOW': 'BLN_SQIN',
        'RESERVOIR_GGL_PREVIOUSINFLOW': 'GGL_SQIN',
        'RESERVOIR_GNG_PREVIOUSINFLOW': 'GNG_SQIN',
        'RESERVOIR_PCT_PREVIOUSINFLOW': 'PCT_SQIN',
        'RESERVOIR_STI_PREVIOUSINFLOW': 'STI_SQIN',
        'RESERVOIR_BLN_PREVIOUSPOOL': 'BLN_PELE',
        'RESERVOIR_GGL_PREVIOUSPOOL': 'GGL_PELE',
        'RESERVOIR_GNG_PREVIOUSPOOL': 'GNG_PELE',
        'RESERVOIR_PCT_PREVIOUSPOOL': 'PCT_PELE',
        'RESERVOIR_STI_PREVIOUSPOOL': 'STI_PELE',
        'RESERVOIR_BLN_PREVIOUSRELEASE': 'BLN_RQOT',
        'RESERVOIR_GGL_PREVIOUSRELEASE': 'GGL_RQOT',
        'RESERVOIR_GNG_PREVIOUSRELEASE': 'GNG_RQOT',
        'RESERVOIR_PCT_PREVIOUSRELEASE': 'PCT_RQOT',
        'RESERVOIR_STI_PREVIOUSRELEASE': 'STI_RQOT',
        'RESERVOIR_BLN_PREVIOUSWITHDRAW': 'BLN_WITHDRAW',
        'RESERVOIR_GGL_PREVIOUSWITHDRAW': 'GGL_WITHDRAW',
        'RESERVOIR_GNG_PREVIOUSWITHDRAW': 'GNG_WITHDRAW',
        'RESERVOIR_PCT_PREVIOUSWITHDRAW': 'PCT_WITHDRAW',
        'RESERVOIR_STI_PREVIOUSWITHDRAW': 'STI_WITHDRAW'}
    search_patterns = []
    for i,j in data_needed.items():
        params = nwsfs_datatype_mapping_df['DATATYPE'==j.split('_')[1]][["DIMENSIONS", "OHD UNIT","FEWS UNITS"]].values
        search_patterns.append(params)
    timeModifier = {}
    for key, value in data_needed.items():
        if 'PREVIOUS' in key:
            timeModifier[key] = -1
        else:
            timeModifier[key] = 0
        print('        ',key,'    ',timeModifier[key])
    # --- Define desired search patterns (format: "LOCATION_DATATYPE", e.g. "BLNT2_QIN") ---
    # search_patterns = ['TEST_QIN', 'GETT2_QIN']
    search_patterns = ['TEST_QIN_6_L_M', 'GETT2_QIN_6_V_M3']
    
    # --- Define processing parameters ---
    start_date = "2005-01-04"
    end_date   = "2005-04-15"
    window     = 5
    history    = 10    
    
    df,ts_metadata = fine_observed_values_at_time(data,timeModifier, start_date, end_date, window, history)
    if ts_metadata is not None:
        print('head')
        print(df.head())
        print('tail')
        print(df.tail())
        with open('ts_metadata.json', 'w') as f:
            json.dump(ts_metadata, f, indent=4)

    # NEW: Retrieve and print values at start time and at start time minus one.
    start_keys = ["BLN_PELV", "GGL_PELV", "GNG_PELV", "PCT_PELV", "STI_PELV"]
    start_minus_one_keys = [
        "BLN_SQIN TIME-1", "BLN_PELE TIME-1", "BLN_RQOT TIME-1",
        "GGL_SQIN TIME-1", "GGL_PELE TIME-1", "GGL_RQOT TIME-1",
        "PCT_SQIN TIME-1", "PCT_PELE TIME-1", "PCT_RQOT TIME-1",
        "STI_SQIN TIME-1", "STI_PELE TIME-1", "STI_RQOT TIME-1",
        "GNG_SQIN TIME-1", "GNG_PELE TIME-1", "GNG_RQOT TIME-1"
    ]
    states_file = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"
    
    # Read states file
    states_dict = read_states_file(states_file)
    
    # Print values
    print_state_values(states_dict, start_keys, "Start time")
    print_state_values(states_dict, start_minus_one_keys, "Start time minus one")
