import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import glob
import json
def load_timeseries_data(observed_path, forecast_path, location):
    """
    Loads observed and forecast CSV files and returns dataframes.
    """
    df_observed = pd.read_csv(observed_path)
    df_observed['time'] = pd.to_datetime(df_observed['time'])
    # Use only the time column and the desired location.
    df_observed = df_observed[['time', location]].rename(columns={location: 'value'})
    
    df_forecast = pd.read_csv(forecast_path)
    df_forecast['time'] = pd.to_datetime(df_forecast['time'])
    return df_observed, df_forecast

def process_rolling_forecast(df_observed, df_forecast, location, datatype, window_days, history_days, start_date, end_date):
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
            
            # Get forecast window (skipping forecast for current_date)
            forecast_start = current_date
            forecast_end = current_date + timedelta(days=window_days)
            forecast_series = df_forecast[ensemble_col].loc[forecast_start:forecast_end].copy()
            forecast_window = forecast_series.to_frame(name='value')
            forecast_window = forecast_window.loc[current_date + timedelta(days=1):]
            
            # Concatenate observed and forecast data
            window_data = pd.concat([observed_window, forecast_window])
            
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
    if not observed_files == None:
        observed_path = observed_files[0]
    if not forecast_files == None:
        forecast_path = forecast_files[0]
    
    df_observed, df_forecast = load_timeseries_data(observed_path, forecast_path, location)
    
    result, ts_metadata = process_rolling_forecast(df_observed, df_forecast, location, datatype,
                                                     window_days, history_days, start_date, end_date)
    # print(f"Metadata for {location} ({datatype}):", ts_metadata)
    ts_metadata = {'data':ts_metadata,'datatype':datatype, 'interval':interval,'measurement':measurement,'unit': unit}
    return result,ts_metadata

def concatenate_observed_and_forecast_timeseries(search_patterns, start_date, end_date, window, history):
    """
    Iterates over search patterns, processes each location/datatype pair, and concatenates results.
    """
    # remember to remove the following; it is only for test
    # search_patterns = ['TEST_QIN_6_L_M', 'GETT2_QIN_6_V_M3']
    match_datatypes = {'QIN':'SQIN','RQOT':'SQIN','PELV':'PELE','MAPE':'MAPE','MAP':'MAP','QINE':'SQIN'}
    
    # --- Define base folders ---
    forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
    observed_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_observed_data_folder'
    
    all_results = []
    location_ts_metadata = {}
    locations_with_missing_observed_data = []
    locations_with_missing_forecast_data = []
    locations_with_invalid_pattern = []

    forecast_files = None
    observed_files = None
    for pattern in search_patterns:
        print(f"Processing search pattern: {pattern}")
        observed_data =  False
        if pattern.split('_')[1] in ['QIN','RQOT','PELV','MAPE','MAP','QINE']  or '_W' in pattern.split('_')[1] :
            observed_data = True
        else:
            observed_data = False
        # Pattern example: "BLNT2_QIN"
        if len(pattern.split('_')) != 5:
            print(f"Invalid pattern format: {pattern}")
            locations_with_invalid_pattern.append(pattern)
            continue
        else:
            
            location, obs_datatype,interval,measurement,unit = pattern.split('_')
            # Determine forecast datatype using the mapping
            forecast_datatype = match_datatypes[obs_datatype]
            
            # Search for files
 
            observed_pattern = f"{observed_folder}/processed_instantaneous_{obs_datatype}.csv"
            observed_files = glob.glob(observed_pattern)
            if not observed_files:
                locations_with_missing_observed_data.append(location)

            forecast_pattern = f"{forecast_folder}/{location}_instantaneous_{forecast_datatype}_forecast_processed.csv"
            forecast_files = glob.glob(forecast_pattern)
            if not forecast_files:
                locations_with_missing_forecast_data.append(location)
            # there is no point to concatenate observed and forecast if either one is missing
            if len(observed_files) == 0 or len(forecast_files) == 0 :
                print(f"No matching files found for pattern: {pattern}")
                continue
            
            res,ts_metadata = process_from_datatype_pair(location, obs_datatype,interval,measurement,unit, observed_files, forecast_files,
                                            window_days=window,
                                            history_days=history,
                                            start_date=start_date,
                                            end_date=end_date)
            if res is not None:
                all_results.append(res)
                location_ts_metadata[location] = ts_metadata
    print("locations_with_invalid_pattern:")
    for p in locations_with_invalid_pattern:
        print(p)
        
    print()
    print("Locations with missing observed data:")
    for p in  locations_with_missing_observed_data:
        print(p)
    print()
    print("Locations with missing forecast data:")
    for p in locations_with_missing_forecast_data:
        print(p)   
    print()
    if all_results:
        final_result = pd.concat(all_results, ignore_index=True)
        print("Analysis complete from concatenate_observed_and_forecast_timeseries")

        return final_result, location_ts_metadata
    else:
        print("No results to process.")
        return None

if __name__ == "__main__":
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





