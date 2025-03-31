# import os

# def parse_value(val):
#     try:
#         if '.' in val:
#             return float(val)
#         else:
#             return int(val)
#     except ValueError:
#         return val

# data_dict = {}
# file_path = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"

# if os.path.exists(file_path):
#     with open(file_path, 'r') as f:
#         for line in f:
#             line = line.strip()
#             # Skip empty lines or comments
#             if not line or line.startswith("//"):
#                 continue
#             if "=" in line:
#                 key, value = line.split("=", 1)
#                 key = key.strip()
#                 value = value.strip()
#                 data_dict[key] = parse_value(value)
# else:
#     print("File not found:", file_path)

# keys = (set([k.split('_')[0].strip() for k in data_dict.keys() if len(k.split('_')) > 1]))
# keys2 = (set([k.split('_')[1].strip() for k in data_dict.keys() if len(k.split('_')) > 1]))

# for k in sorted(keys):
#     print(k)
# print()

# for k in sorted(keys2):
#     print(k)
# print()
# RESERVOIRS_LIST = ['PCT','BLNT2','BLN','STI','GGL','GNG']
# INFLOW_SITES_LIST = ['BLNT2','GNGT2','GGLT2','STIT2','PCTT2']

# print('related to reservoirs')
# VARS_related_to_Reservoir_INITIALPOOLs = []
# for k in data_dict.keys():
#     if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST:
#         VARS_related_to_Reservoir_INITIALPOOLs.append(k)
#         print(k,'    ',data_dict[k])
# print()

# print('related to reservoir INITIALPOOLs')
# VARS_related_to_Reservoir = []
# VARS_related_to_Reservoir_other = []
# for k in data_dict.keys():
#     if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL':
#         VARS_related_to_Reservoir_INITIALPOOLs.append(k)
#         print(k,'    ',data_dict[k])
#     elif k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST:
#         VARS_related_to_Reservoir_other.append(k)
#         print(k,'    ',data_dict[k])
# print()

# print('related to Nodes')
# VARS_related_to_Nodes = []
# node_keys_sorted = sorted(
#     [k for k in data_dict.keys() if k.split('_')[0] == 'NODE' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2],
#     key=lambda k: k.split('_')[2]
# )
# for k in node_keys_sorted:
#     VARS_related_to_Nodes = []
#     print(k, '    ', data_dict[k])

# print('related to Lookups')
# VARS_related_to_Lookups = []
# node_keys_sorted = sorted(
#     [k for k in data_dict.keys() if k.split('_')[0] == 'LOOKUP3' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2],
#     key=lambda k: k.split('_')[1]
# )
# for k in node_keys_sorted:
#     VARS_related_to_Lookups.append(k)
#     print(k, '    ', data_dict[k])

# print('related to LAGK')
# LAKG_KEYS =  {k:v for k,v in data_dict.items() if len(k.split('_')) > 1}

# VARS_related_to_LAGK = []
# node_keys_sorted = sorted(
#     [k for k in LAKG_KEYS.keys() if k.split('_')[1] == 'LAGK' and k.split('_')[0] in INFLOW_SITES_LIST],
#     key=lambda k: k.split('_')[0]
# )
# for k in node_keys_sorted:
#     VARS_related_to_LAGK.append(k)
#     print(k, '    ', data_dict[k])
# # for i,j in data_dict.items():
# #     print(i,'    ',j)
import os
import random
import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import glob
import json
def load_timeseries_data(observed_path, location):
    """
    Loads observed and forecast CSV files and returns dataframes.
    """
    df_observed = pd.read_csv(observed_path)
    df_observed['time'] = pd.to_datetime(df_observed['time'])
    # Use only the time column and the desired location.
    df_observed = df_observed[['time', location]].rename(columns={location: 'value'})
    
 
    return df_observed

def process_rolling_forecast(df_observed,  location, datatype, window_days, history_days, start_date, end_date):
    """
    Processes rolling windows of observed and forecast timeseries.
    Returns the combined forecast dataframe and metadata.
    """
    # Set index for easier slicing
    df_observed = df_observed.set_index('time')
    
    # Determine analysis period
    analysis_start = pd.to_datetime(start_date) if start_date else df_observed.index.min()
    analysis_end = pd.to_datetime(end_date) if end_date else df_observed.index.max()
    
    # Identify ensemble forecast columns based on naming conventions.
    if 'forecast_time' in df_forecast.columns:
        ensemble_columns = [col for col in df_forecast.columns if col not in ['time', 'forecast_time']]
    else:
        ensemble_columns = [col for col in df_forecast.columns if col.startswith(f'{location}_ensemble_')]
    
    if not ensemble_columns:
        print(f"No ensemble forecasts found for {location}")
        return None, None
    
    df_forecast = df_forecast.set_index('time')
    
    all_ensemble_results = {}
    metadata = {}
    
    for ensemble_col in ensemble_columns:
        windows = []
        window_meta = {}
        current_date = analysis_start
        run_count = 0
        while current_date <= analysis_end:
            # Get observed history window (inclusive current_date)
            history_start = current_date - timedelta(days=history_days)
            observed_window = df_observed.loc[history_start:current_date].copy()
            
            # Concatenate observed and forecast data
            window_data = observed_window
            
            # (Optional transformation: uncomment if needed)
            # window_data['value_sqrt'] = np.sqrt(window_data['value'].clip(lower=0))
            
            # Add metadata columns
            window_data['window_start'] = current_date
            window_data['location'] = location
            window_data['datatype'] = datatype
            window_data['ensemble'] = ensemble_col
            
            # Save metadata for this window if required, converting Series to a list for JSON
            window_meta[run_count ] = {
                'length': len(window_data),
                'time': window_data.index.strftime('%Y%m%d%H').tolist() if not window_data.empty else None,
                'value': window_data['value'].tolist() if not window_data.empty else None
            }
            
            windows.append(window_data)
            current_date += timedelta(days=window_days)
            run_count += 1
        
        # Combine windows for the ensemble and record metadata
        if windows:
            ensemble_result = pd.concat(windows, keys=range(len(windows))).reset_index().rename(columns={'level_0': 'window_number'})
            all_ensemble_results[ensemble_col] = ensemble_result
            metadata[ensemble_col] = window_meta
    
    # Combine results from all ensembles and return along with metadata.
    final_result = pd.concat(all_ensemble_results.values(), ignore_index=True)
    return final_result, metadata

def process_from_datatype_pair(location, datatype,interval,measurement,unit, observed_files, forecast_files, window_days=15, history_days=15, start_date=None, end_date=None):
    """
    Loads the CSV files for a location/datatype pair and processes the rolling forecast.
    """
    # Pick first matching file from the list.
    observed_path = observed_files[0]
 
    
    df_observed  = load_timeseries_data(observed_path location)
    
    result, ts_metadata = process_rolling_forecast(df_observed,  location, datatype,
                                                     window_days, history_days, start_date, end_date)
    # print(f"Metadata for {location} ({datatype}):", ts_metadata)
    ts_metadata = {'data':ts_metadata,'datatype':datatype, 'interval':interval,'measurement':measurement,'unit': unit}
    return result,ts_metadata

def concatenate_observed_and_forecast_timeseries(search_patterns, start_date, end_date, window, history):
    """
    Iterates over search patterns, processes each location/datatype pair, and concatenates results.
    """
    # remember to remove the following; it is only for test
    search_patterns = ['TEST_QIN_6_L_M', 'GETT2_QIN_6_V_M3']
    match_datatypes = {'QIN': 'SQIN', 'PELV': 'PELE'}
    forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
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
 
        
 
        
        res,ts_metadata = process_from_datatype_pair(location, obs_datatype,interval,measurement,unit, observed_files, 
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
            print('input',var, '    ', data_dict[var])
            data_dict[var] = modify_statesI_value(data_dict[var], percentage)
            print('output',var, '    ', data_dict[var])
        print(f'{vars_idx}---------')
            # Write modified values to a new statesI.txt file
        output_file_path = os.path.join(output_directory, f"statesI_modified_{vars_idx*10+j}.txt")

        with open(output_file_path, 'w') as f:
            for key, value in data_dict.items():
                f.write(f"{key}={value}\n")

        print(f"Modified statesI.txt file has been written to {output_file_path}")


# if __name__ == "__main__":
#     file_path = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"
#     output_directory = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/"
#     data_dict, var_dict = get_statesI_dict(file_path)
#     for i,j in var_dict.items():
#         print(i)

#         for k in j:
#             print('        ',k)
#     print('--------------------')

if __name__ == "__main__":
    data = {'INITIALPOOL':{
        "RESERVOIR_BLN_INITIALPOOL": "BLN_PELV",
        "RESERVOIR_GGL_INITIALPOOL": "GGL_PELV",
        "RESERVOIR_GNG_INITIALPOOL": "GNG_PELV",
        "RESERVOIR_PCT_INITIALPOOL": "PCT_PELV",
        "RESERVOIR_STI_INITIALPOOL": "STI_PELV"},
    'INITIALINFLOW':{
        'RESERVOIR_BLN_INITIALINFLOW': 'BLN_SQIN',
        'RESERVOIR_GGL_INITIALINFLOW': 'GGL_SQIN',
        'RESERVOIR_GNG_INITIALINFLOW': 'GNG_SQIN',
        'RESERVOIR_PCT_INITIALINFLOW': 'PCT_SQIN',
        'RESERVOIR_STI_INITIALINFLOW': 'STI_SQIN'},
    'INITIALRELEASE':{
        'RESERVOIR_BLN_INITIALRELEASE': 'BLN_RQOT',
        'RESERVOIR_GGL_INITIALRELEASE': 'GGL_RQOT',
        'RESERVOIR_GNG_INITIALRELEASE': 'GNG_RQOT',
        'RESERVOIR_PCT_INITIALRELEASE': 'PCT_RQOT',
        'RESERVOIR_STI_INITIALRELEASE': 'STI_RQOT'},
    'INITIALWITHDRAW':{
        'RESERVOIR_BLN_INITIALWITHDRAW': 'BLN_INITIALWITHDRAW',
        'RESERVOIR_GGL_INITIALWITHDRAW': 'GGL_INITIALWITHDRAW',
        'RESERVOIR_GNG_INITIALWITHDRAW': 'GNG_INITIALWITHDRAW',
        'RESERVOIR_PCT_INITIALWITHDRAW': 'PCT_INITIALWITHDRAW',
        'RESERVOIR_STI_INITIALWITHDRAW': 'STI_INITIALWITHDRAW'},
    'PREVIOUSINFLOW':{
        'RESERVOIR_BLN_PREVIOUSINFLOW': 'BLN_SQIN TIME-1',
        'RESERVOIR_GGL_PREVIOUSINFLOW': 'GGL_SQIN TIME-1',
        'RESERVOIR_GNG_PREVIOUSINFLOW': 'GNG_SQIN TIME-1',
        'RESERVOIR_PCT_PREVIOUSINFLOW': 'PCT_SQIN TIME-1',
        'RESERVOIR_STI_PREVIOUSINFLOW': 'STI_SQIN TIME-1'},
    'PREVIOUSPOOL':{
        'RESERVOIR_BLN_PREVIOUSPOOL': 'BLN_PELE TIME-1',
        'RESERVOIR_GGL_PREVIOUSPOOL': 'GGL_PELE TIME-1',
        'RESERVOIR_GNG_PREVIOUSPOOL': 'GNG_PELE TIME-1',
        'RESERVOIR_PCT_PREVIOUSPOOL': 'PCT_PELE TIME-1',
        'RESERVOIR_STI_PREVIOUSPOOL': 'STI_PELE TIME-1'},
    'PREVIOUSRELEASE':{
        'RESERVOIR_BLN_PREVIOUSRELEASE': 'BLN_RQOT TIME-1',
        'RESERVOIR_GGL_PREVIOUSRELEASE': 'GGL_RQOT TIME-1',
        'RESERVOIR_GNG_PREVIOUSRELEASE': 'GNG_RQOT TIME-1',
        'RESERVOIR_PCT_PREVIOUSRELEASE': 'PCT_RQOT TIME-1',
        'RESERVOIR_STI_PREVIOUSRELEASE': 'STI_RQOT TIME-1'},
    'PREVIOUSWITHDRAW':{
        'RESERVOIR_BLN_PREVIOUSWITHDRAW': 'BLN_PREVIOUSWITHDRAW',
        'RESERVOIR_GGL_PREVIOUSWITHDRAW': 'GGL_PREVIOUSWITHDRAW',
        'RESERVOIR_GNG_PREVIOUSWITHDRAW': 'GNG_PREVIOUSWITHDRAW',
        'RESERVOIR_PCT_PREVIOUSWITHDRAW': 'PCT_PREVIOUSWITHDRAW',
        'RESERVOIR_STI_PREVIOUSWITHDRAW': 'STI_PREVIOUSWITHDRAW'}
     }
     
    for key, sets in data.items():
        print(key)
        for k,v in sets.items():
            print('        ',k,'    ',v)
    # --- Define desired search patterns (format: "LOCATION_DATATYPE", e.g. "BLNT2_QIN") ---
    # search_patterns = ['TEST_QIN', 'GETT2_QIN']
    search_patterns = ['TEST_QIN_6_L_M', 'GETT2_QIN_6_V_M3']
    
    # --- Define processing parameters ---
    start_date = "2005-01-04"
    end_date   = "2005-04-15"
    window     = 5
    history    = 10    
    
    df,ts_metadata = concatenate_observed_and_forecast_timeseries(search_patterns, start_date, end_date, window, history)
    if ts_metadata is not None:
        print('head')
        print(df.head())
        print('tail')
        print(df.tail())
        with open('ts_metadata.json', 'w') as f:
            json.dump(ts_metadata, f, indent=4)
    '''
    0
         RESERVOIR_BLN_INITIALPOOL
         RESERVOIR_GGL_INITIALPOOL
         RESERVOIR_GNG_INITIALPOOL
         RESERVOIR_PCT_INITIALPOOL
         RESERVOIR_STI_INITIALPOOL

        [BLN_PELV,GGL_PELV,GNG_PELV,PCT_PELV,STI_PELV]
       
    1
         RESERVOIR_BLN_INITIALINFLOW
         RESERVOIR_BLN_INITIALRELEASE
         RESERVOIR_BLN_INITIALWITHDRAW
         RESERVOIR_BLN_PREVIOUSINFLOW
         RESERVOIR_BLN_PREVIOUSPOOL
         RESERVOIR_BLN_PREVIOUSRELEASE
         RESERVOIR_BLN_PREVIOUSWITHDRAW
         RESERVOIR_GGL_INITIALINFLOW
         RESERVOIR_GGL_INITIALRELEASE
         RESERVOIR_GGL_INITIALWITHDRAW
         RESERVOIR_GGL_PREVIOUSINFLOW
         RESERVOIR_GGL_PREVIOUSPOOL
         RESERVOIR_GGL_PREVIOUSRELEASE
         RESERVOIR_GGL_PREVIOUSWITHDRAW
         RESERVOIR_GNG_INITIALINFLOW
         RESERVOIR_GNG_INITIALRELEASE
         RESERVOIR_GNG_INITIALWITHDRAW
         RESERVOIR_GNG_PREVIOUSINFLOW
         RESERVOIR_GNG_PREVIOUSPOOL
         RESERVOIR_GNG_PREVIOUSRELEASE
         RESERVOIR_GNG_PREVIOUSWITHDRAW
         RESERVOIR_PCT_INITIALINFLOW
         RESERVOIR_PCT_INITIALRELEASE
         RESERVOIR_PCT_INITIALWITHDRAW
         RESERVOIR_PCT_PREVIOUSINFLOW
         RESERVOIR_PCT_PREVIOUSPOOL
         RESERVOIR_PCT_PREVIOUSRELEASE
         RESERVOIR_PCT_PREVIOUSWITHDRAW
         RESERVOIR_STI_INITIALINFLOW
         RESERVOIR_STI_INITIALRELEASE
         RESERVOIR_STI_INITIALWITHDRAW
         RESERVOIR_STI_PREVIOUSINFLOW
         RESERVOIR_STI_PREVIOUSPOOL
         RESERVOIR_STI_PREVIOUSRELEASE
         RESERVOIR_STI_PREVIOUSWITHDRAW

        [RESERVOIR_BLN_PREVIOUSWITHDRAW,RESERVOIR_GGL_PREVIOUSWITHDRAW,RESERVOIR_GNG_PREVIOUSWITHDRAW,RESERVOIR_PCT_PREVIOUSWITHDRAW,RESERVOIR_STI_PREVIOUSWITHDRAW]
        [RESERVOIR_BLN_SQIN TIME-1,RESERVOIR_BLN_PELE TIME-1,RESERVOIR_BLN_RQOT TIME-1,RESERVOIR_GGL_SQIN TIME-1,RESERVOIR_GGL_PELE TIME-1,RESERVOIR_GGL_RQOT TIME-1,RESERVOIR_PCT_SQIN TIME-1,RESERVOIR_PCT_PELE TIME-1,RESERVOIR_PCT_RQOT,TIME-1,RESERVOIR_STI_SQIN TIME-1,RESERVOIR_STI_PELE TIME-1,RESERVOIR_STI_RQOT TIME-1,RESERVOIR_GNG_SQIN TIME-1,RESERVOIR_GNG_PELE TIME-1,RESERVOIR_GNG_RQOT TIME-1]
        [RESERVOIR_BLN_INITIALWITHDRAW,RESERVOIR_GGL_INITIALWITHDRAW,RESERVOIR_GNG_INITIALWITHDRAW,RESERVOIR_PCT_INITIALWITHDRAW,RESERVOIR_STI_INITIALWITHDRAW]
        [RESERVOIR_BLN_SQIN,RESERVOIR_GGL_SQIN,RESERVOIR_GNG_SQIN,RESERVOIR_PCT_SQIN,RESERVOIR_STI_SQIN]
        [RESERVOIR_BLN_RQOT,RESERVOIR_GGL_RQOT,RESERVOIR_GNG_RQOT,RESERVOIR_PCT_RQOT,RESERVOIR_STI_RQOT]



    '''