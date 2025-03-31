import pandas as pd
import os

def process_forecast_data(file_path, location_name, start_date=None, end_date=None):
    """
    Read forecast data and pivot it to have time as index and ensemble members as columns.
    
    Args:
        file_path (str): Path to the CSV file
        location_name (str): Location to filter for (e.g., 'BLNT2')
        start_date (str, optional): Start date for filtering (format: 'YYYY-MM-DD HH:MM')
        end_date (str, optional): End date for filtering (format: 'YYYY-MM-DD HH:MM')
    
    Returns:
        pd.DataFrame: Pivoted DataFrame with time as index and ensemble members as columns
    """
    # Read the CSV file
    df = pd.read_csv(file_path)
    
    # Convert time columns to datetime
    df['time'] = pd.to_datetime(df['time'])
    df['forecast_time'] = pd.to_datetime(df['forecast_time'])
    
    # Filter by location
    df = df[df['location'] == location_name]
    
    # Apply date filters if provided
    if start_date:
        df = df[df['time'] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df['time'] <= pd.to_datetime(end_date)]

    # Create a composite key using time and forecast_time to handle duplicates
    df['time_key'] = df['time'].astype(str) + '_' + df['forecast_time'].astype(str)
    
    # Pivot the data using the composite key
    df_pivoted = df.pivot(
        index=['time', 'forecast_time'],
        columns='ensemble_member',
        values='value'
    )
    
    # Sort columns numerically
    df_pivoted = df_pivoted.reindex(sorted(df_pivoted.columns), axis=1)
    
    # Store metadata as attributes
    df_pivoted.attrs['location'] = location_name
    df_pivoted.attrs['station_name'] = df['station_name'].iloc[0]
    df_pivoted.attrs['units'] = df['units'].iloc[0]
    df_pivoted.attrs['parameter'] = df['parameter'].iloc[0]
    df_pivoted.attrs['ensemble_id'] = df['ensemble_id'].iloc[0]
    
    return df_pivoted

# Example usage:
if __name__ == "__main__":
    input_folder = 'forecast_data_folder'
    output_folder = 'processed_forecast_data_folder'
    
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Get all CSV files in the input folder
    csv_files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]
    
    print(f"Found {len(csv_files)} CSV files to process")
    
    # Process each CSV file
    for file_name in csv_files:
        print(f"\nProcessing: {file_name}")
        input_file_path = os.path.join(input_folder, file_name)
        
        try:
            # Read the CSV file to get unique locations
            df = pd.read_csv(input_file_path)
            
            # Print sample of data to debug
            print("\nSample of input data:")
            print(df.head())
            print("\nColumns in the data:")
            print(df.columns.tolist())
            
            locations = df['location'].unique()
            print(f"\nFound locations: {locations}")
            
            for location in locations:
                print(f"\nProcessing location: {location}")
                
                # Process the data
                result = process_forecast_data(
                    file_path=input_file_path,
                    location_name=location
                )
                
                # Create output filename
                output_filename = f"{location}_{os.path.splitext(file_name)[0]}_processed.csv"
                output_file_path = os.path.join(output_folder, output_filename)
                
                # Save to CSV
                result.to_csv(output_file_path)
                
                # Print information about the processed data
                print(f"\nProcessed forecast data for {result.attrs['location']}")
                print(f"Station: {result.attrs['station_name']}")
                print(f"Parameter: {result.attrs['parameter']}")
                print(f"Units: {result.attrs['units']}")
                print(f"Shape: {result.shape}")
                print(f"Saved to: {output_file_path}")
                
        except Exception as e:
            print(f"Error processing {file_name}: {str(e)}")
            print("Full error:")
            import traceback
            print(traceback.format_exc())
            continue
