import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import argparse

def apply_sqrt_to_rolling_forecast(df_observed, df_forecast, locations, window_days=15, history_days=15, start_date=None, end_date=None):
    """
    Applies square root to concatenated observed and forecast timeseries using a rolling window.
    Processes multiple locations and their ensemble forecasts separately.
    
    Args:
        start_date (str): Optional start date in YYYY-MM-DD format
        end_date (str): Optional end date in YYYY-MM-DD format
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
        
        # Get ensemble columns for current location
        ensemble_columns = [col for col in df_forecast.columns 
                          if col.startswith(f'{location}_ensemble_')]
        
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
                
                # Concatenate observed and forecast data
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

def create_sample_data(num_ensembles=5):

    """Creates sample data files with multiple ensemble forecasts for two locations"""
    dates = pd.date_range(start='2025-01-01', end='2025-12-31', freq='D')
    n_days = len(dates)
    # Create observed data for both locations
    df_observed = pd.DataFrame({
        'time': dates,
        'BLNT2': np.random.uniform(20, 20.1, len(dates)) + dates.dayofyear,
        'GGLT2': np.random.uniform(30, 30.1, len(dates)) + dates.dayofyear  # Different range for variation
    })
    
    # Create forecast data with multiple ensembles for both locations
    # forecast_data = {'time': dates}
    # for l,location in enumerate(['BLNT2', 'GGLT2']):
    #     for i in range(num_ensembles):
    #         # Add some random variation for each ensemble
    #         base_forecast = [i+0.25*l for j  in range(len(dates))] #np.random.uniform(20, 120, len(dates))
    #         ensemble_noise = [0 for j  in range(len(dates))]  #np.random.normal(0, 0.1, len(dates))
    #         forecast_data[f'{location}_ensemble_{i}'] = base_forecast + ensemble_noise
    
    forecast_data = {'time': dates}
    for l, location in enumerate(['BLNT2', 'GGLT2']):
        for i in range(num_ensembles):
            # Create arrays of the correct length
            base_forecast = np.full(n_days, i + 0.25 * l)+ dates.day
            ensemble_noise = np.zeros(n_days)  # or np.random.normal(0, 0.1, n_days)
            forecast_data[f'{location}_ensemble_{i}'] = base_forecast + ensemble_noise
    df_forecast = pd.DataFrame(forecast_data)
    
    # Save to CSV
    df_observed.to_csv('observed_flow.csv', index=False)
    df_forecast.to_csv('forecast_flow.csv', index=False)
    print(f"Created sample data files with {num_ensembles} ensembles for BLNT2 and GGLT2")
    return df_observed, df_forecast

def main():
    parser = argparse.ArgumentParser(description='Forecast Analysis Tool')
    parser.add_argument('--observed', type=str, help='Path to observed flow CSV file')
    parser.add_argument('--forecast', type=str, help='Path to forecast flow CSV file')
    parser.add_argument('--window', type=int, default=15, help='Forecast window size in days')
    parser.add_argument('--history', type=int, default=15, help='History window size in days')
    parser.add_argument('--create-sample', action='store_true', help='Create sample data files')
    parser.add_argument('--num-ensembles', type=int, default=5, help='Number of ensemble forecasts to generate')
    parser.add_argument('--start-date', type=str, help='Start date in YYYY-MM-DD format')
    parser.add_argument('--end-date', type=str, help='End date in YYYY-MM-DD format')
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_data(args.num_ensembles)
        return
    
    if not args.observed or not args.forecast:
        parser.error("Both --observed and --forecast arguments are required")
    
    try:
        # Load data
        df_observed = pd.read_csv(args.observed)
        df_observed['time'] = pd.to_datetime(df_observed['time'])
        print(f"Loaded observed data from {args.observed}")
        
        df_forecast = pd.read_csv(args.forecast)
        df_forecast['time'] = pd.to_datetime(df_forecast['time'])
        print(f"Loaded forecast data from {args.forecast}")
        
        # Define locations
        locations = ['BLNT2', 'GGLT2']
        
        # Run analysis
        result = apply_sqrt_to_rolling_forecast(
            df_observed,
            df_forecast,
            locations,
            window_days=args.window,
            history_days=args.history,
            start_date=args.start_date,
            end_date=args.end_date
        )
        
        # Save results
        output_filename = f"forecast_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        result.to_csv(output_filename, index=False)
        print(f"Analysis complete. Results saved to {output_filename}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())


    '''
python3 math_operations.py --observed observed_flow.csv --forecast forecast_flow.csv --start-date 2025-01-15 --end-date 2025-02-15

    # Create sample data with 5 ensembles for both locations
    python3 math_operations.py --create-sample --num-ensembles 5

    # Process the data
    python3 math_operations.py --observed observed_flow.csv --forecast forecast_flow.csv
    
    # Run analysis with default parameter
    python3 math_operations.py --observed observed_flow.csv --forecast forecast_flow.csv

    # Run analysis with custom parameters:
    python3 math_operations.py --observed observed_flow.csv --forecast forecast_flow.csv --window 15 --history 10

    # To see all available options:
    python3 math_operations.py --help
    '''





