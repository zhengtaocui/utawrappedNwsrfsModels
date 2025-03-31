import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import glob

def apply_sqrt_to_rolling_forecast(df_observed, df_forecast, locations, window_days=15, history_days=15, start_date=None, end_date=None):
    """
    Applies square root to concatenated observed and forecast timeseries using a rolling window.
    Processes multiple locations and their ensemble forecasts separately.
    """
    all_locations_results = {}
    
    for location in locations:
        print(f"\nProcessing location: {location}")
        
        # Extract data for current location
        location_observed = df_observed[['time', location]].copy()
        location_observed = location_observed.rename(columns={location: 'value'})
        location_observed = location_observed.set_index('time')
        
        # Set start and end dates
        analysis_start = pd.to_datetime(start_date) if start_date else location_observed.index.min()
        analysis_end = pd.to_datetime(end_date) if end_date else location_observed.index.max()
        
        # Get ensemble columns (ignoring 'forecast_time')
        if 'forecast_time' in df_forecast.columns:
            ensemble_columns = [col for col in df_forecast.columns if col not in ['time', 'forecast_time']]
        else:
            # Fallback naming convention; e.g. columns starting with "{location}_ensemble_"
            ensemble_columns = [col for col in df_forecast.columns if col.startswith(f'{location}_ensemble_')]
        
        if not ensemble_columns:
            print(f"No ensemble forecasts found for {location}")
            continue
            
        location_forecast = df_forecast[['time'] + ensemble_columns].copy()
        location_forecast = location_forecast.set_index('time')
        
        # Initialize dictionary to store results for each ensemble
        all_ensemble_results = {}
        
        # Process each ensemble for this location
        for ensemble_col in ensemble_columns:
            print(f"  Processing ensemble: {ensemble_col}")
            all_windows = []
            
            # Process each window
            current_date = analysis_start
            while current_date <= analysis_end:
                # Get observed data for the history window
                history_start = current_date - timedelta(days=history_days)
                observed_window = location_observed.loc[history_start:current_date].copy()
                
                # Get forecast data for this ensemble
                forecast_start = current_date
                forecast_end = current_date + timedelta(days=window_days)
                forecast_window = location_forecast[ensemble_col].loc[forecast_start:forecast_end].copy()
                forecast_window = forecast_window.to_frame(name='value')
                
                # Concatenate observed and forecast data, skipping forecast at the exact current_date
                window_data = pd.concat([
                    observed_window,
                    forecast_window.loc[current_date + timedelta(days=1):]
                ])
                
                # Apply sqrt transformation
                window_data['value_sqrt'] = np.sqrt(window_data['value'].clip(lower=0))
                
                # Add metadata
                window_data['window_start'] = current_date
                window_data['location'] = location
                window_data['ensemble'] = ensemble_col
                
                all_windows.append(window_data)
                
                # Move to next window
                current_date += timedelta(days=window_days)
            
            # Combine all windows for this ensemble
            ensemble_result = pd.concat(all_windows, keys=range(len(all_windows)))
            ensemble_result = ensemble_result.reset_index()
            ensemble_result = ensemble_result.rename(columns={'level_0': 'window_number'})
            
            all_ensemble_results[ensemble_col] = ensemble_result
        
        # Combine all ensemble results for this location
        location_result = pd.concat(all_ensemble_results.values(), ignore_index=True)
        all_locations_results[location] = location_result
    
    # Combine results from all locations
    final_result = pd.concat(all_locations_results.values(), ignore_index=True)
    return final_result

def process_from_datatype_pair(datatype_pair, window_days=15, history_days=15, start_date=None, end_date=None):
    # datatype_pair: [forecast_datatype, observed_datatype] (e.g. ['BLNT2_QIN', 'BLNT2_QIN'])
    # Build file paths based on folder locations and naming conventions
    forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
    observed_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_observed_data_folder'
    
    # For forecast, take the first part (e.g., BLNT2) and add the fixed suffix:
    forecast_file = f"{forecast_folder}/{datatype_pair[1].split('_')[0]}_instantaneous_{datatype_pair[1].split('_')[1]}_forecast_processed.csv"
    
    # For observed, use the datatype part after the '_' (e.g., QIN) with fixed prefix.
    observed_file = f"{observed_folder}/processed_instantaneous_{datatype_pair[0].split('_')[1]}.csv"
    
    # Load data
    df_observed = pd.read_csv(observed_file)[['time', datatype_pair[0].split('_')[0]]]
    df_observed['time'] = pd.to_datetime(df_observed['time'])
    
    df_forecast = pd.read_csv(forecast_file)
    df_forecast['time'] = pd.to_datetime(df_forecast['time'])
    
    # Use the observed location name for processing (e.g., 'BLNT2' from 'BLNT2_QIN')
    location = datatype_pair[1].split('_')[0]
    
    result = apply_sqrt_to_rolling_forecast(
        df_observed,
        df_forecast,
        [location],
        window_days=window_days,
        history_days=history_days,
        start_date=start_date,
        end_date=end_date
    )
    
    return result
def concatenate_observed_and_forecast_timeseries(search_patterns,start_date,end_date,window,history):
    match_datatypes = {'QIN':'SQIN',  'PELV':'PELE'}
    # --- Define base folders ---
    forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
    observed_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_observed_data_folder'
    
    results_list = []
    datatype_pairs = []
    for pattern in search_patterns:
        print(f"Processing search pattern: {pattern}")
        # Split the search pattern (e.g. "BLNT2_QIN") into location and datatype parts
        location = pattern.split('_')[0]        # "BLNT2"
        obs_datatype = pattern.split('_')[1]      # "QIN"
        
        # --- Search for matching files in each folder ---
        observed_files = glob.glob(f"{observed_folder}/processed_instantaneous_{obs_datatype}.csv")
        forecast_files = glob.glob(f"{forecast_folder}/{location}_instantaneous_{match_datatypes[obs_datatype]}_forecast_processed.csv")
        if not observed_files or not forecast_files:
            print(f"No matching files found for pattern: {pattern}")
        else:
            datatype_pairs.append(f'{location}_{obs_datatype}')
            datatype_pairs.append(f'{location}_{match_datatypes[obs_datatype]}')


    
            res = process_from_datatype_pair(datatype_pairs,
                                             window_days=window,
                                             history_days=history,
                                             start_date=start_date,
                                             end_date=end_date)
            results_list.append(res)
    
    if results_list:
        final_result = pd.concat(results_list, ignore_index=True)
        print('Analysis complete from concatenate_observed_and_forecast_timeseries')
        return final_result
        

    else:
        print("No results to process.")
if __name__ == "__main__":

    # --- Define desired search pattern(s) first (format: "LOCATION_DATATYPE", e.g. "BLNT2_QIN") ---
    search_patterns = ['TEST_QIN', 'GGLT2_QIN']
    
    # --- Define other processing parameters ---
    start_date = "2005-01-04"
    end_date   = "2005-04-15"
    window     = 10
    history    = 5    
    
    df  = concatenate_observed_and_forecast_timeseries(search_patterns,start_date,end_date,window,history)
    print (df.head())

# if __name__ == "__main__":

#     # matching datatypes for observed and forecasted
#     match_datatypes = {'QIN':'SQIN',  'PELV':'PELE'}
#     # --- Define desired search pattern(s) first (format: "LOCATION_DATATYPE", e.g. "BLNT2_QIN") ---
#     search_patterns = ['TEST_QIN', 'GGLT2_QIN']
    
#     # --- Define other processing parameters ---
#     start_date = "2005-01-04"
#     end_date   = "2005-04-15"
#     window     = 10
#     history    = 5
    
#     # --- Define base folders ---
#     forecast_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_forecast_data_folder'
#     observed_folder = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/processed_observed_data_folder'
    
#     results_list = []
#     datatype_pairs = []
#     for pattern in search_patterns:
#         print(f"Processing search pattern: {pattern}")
#         # Split the search pattern (e.g. "BLNT2_QIN") into location and datatype parts
#         location = pattern.split('_')[0]        # "BLNT2"
#         obs_datatype = pattern.split('_')[1]      # "QIN"
        
#         # --- Search for matching files in each folder ---
#         observed_files = glob.glob(f"{observed_folder}/processed_instantaneous_{obs_datatype}.csv")
#         forecast_files = glob.glob(f"{forecast_folder}/{location}_instantaneous_{match_datatypes[obs_datatype]}_forecast_processed.csv")
#         if not observed_files or not forecast_files:
#             print(f"No matching files found for pattern: {pattern}")
#         else:
#             datatype_pairs.append(f'{location}_{obs_datatype}')
#             datatype_pairs.append(f'{location}_{match_datatypes[obs_datatype]}')


    
#             res = process_from_datatype_pair(datatype_pairs,
#                                              window_days=window,
#                                              history_days=history,
#                                              start_date=start_date,
#                                              end_date=end_date)
#             results_list.append(res)
    
#     if results_list:
#         final_result = pd.concat(results_list, ignore_index=True)
#         output_filename = f"forecast_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
#         final_result.to_csv(output_filename, index=False)
#         print(f"Analysis complete. Results saved to {output_filename}")
#     else:
#         print("No results to process.")





