import math
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import argparse
import os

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

def process_flow_data(csv_path, filter_field='flag', filter_value=2):
    """
    Reads a CSV file, filters by a specified field value, and pivots the data.
    
    Args:
        csv_path (str): Path to the CSV file
        filter_field (str): Field to filter on (default: 'flag')
        filter_value (any): Value to filter by (default: 2)
    
    Returns:
        pd.DataFrame: Pivoted DataFrame with time as index and locations as columns
    """
    try:
        # Read the CSV file
        df = pd.read_csv(csv_path)
        
        # Convert time column to datetime
        df['time'] = pd.to_datetime(df['time'])
        
        # Filter the dataframe if filter_field is provided
        if filter_field and filter_value is not None:
            df = df[df[filter_field] == filter_value]
        
        # Pivot the dataframe
        df_pivoted = df.pivot(
            index='time',
            columns='location',
            values='value'
        )
        
        # Sort by time
        df_pivoted = df_pivoted.sort_index()
        
        # Store units as attribute (might be useful later)
        df_pivoted.attrs['units'] = df['units'].iloc[0] if not df['units'].empty else None
        
        return df_pivoted
        
    except Exception as e:
        print(f"Error processing CSV file: {str(e)}")
        return None

# if __name__ == "__main__":
#     exit(main())

# Example usage
if __name__ == "__main__":
    # Example usage

    input_folder = 'observed_data_folder'
    output_folder = 'processed_observed_data_folder'
    
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Get all CSV files in the input folder
    # csv_files = [f for f in os.listdir(input_folder) if f.endswith('QIN.csv')]
    csv_files = [f for f in os.listdir(input_folder)]
    print(f"Found {len(csv_files)} CSV files to process")
    
    # Process each CSV file
    for file_name in csv_files:
        print(f"\nProcessing: {file_name}")
        csv_path = os.path.join(input_folder, file_name)
        
        # Process with default filter (flag=2)
        df_result = process_flow_data(csv_path)
        
        if df_result is not None:
            print(f"Successfully processed {file_name}")
            print("\nProcessed Data Sample:")
            print(df_result.head())
            print(f"Data units: {df_result.attrs.get('units', 'Not specified')}")
            
            # Save to new CSV
            output_path = os.path.join(output_folder, f"processed_{file_name}")
            df_result.to_csv(output_path)
            print(f"Saved processed data to: {output_path}")
            
            # Basic statistics
            print("\nBasic Statistics:")
            print(df_result.describe())
            
            # Check for missing values
            missing_counts = df_result.isnull().sum()
            print("\nMissing values per location:")
            print(missing_counts)
            print("-" * 50)
        else:
            print(f"Failed to process {file_name}")