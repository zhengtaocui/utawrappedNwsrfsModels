import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import subprocess
import os

def generate_test_data():
    """Generate test data with known patterns for validation"""
    # Create date range
    dates = pd.date_range(start='2025-01-01', end='2025-03-31', freq='D')
    n_days = len(dates)
    
    # Create observed data with known pattern
    # BLNT2: Base 20 + day of year + small random noise
    # GGLT2: Base 30 + day of year + small random noise
    df_observed = pd.DataFrame({
        'time': dates,
        'BLNT2': 20 + dates.dayofyear + np.random.normal(0, 0.1, n_days),
        'GGLT2': 30 + dates.dayofyear + np.random.normal(0, 0.1, n_days)
    })
    
    # Create forecast data
    forecast_data = {'time': dates}
    num_ensembles = 3
    
    for location, base_value in [('BLNT2', 20), ('GGLT2', 30)]:
        for i in range(num_ensembles):
            # Each ensemble is base_value + day of month + ensemble number + small noise
            forecast_data[f'{location}_ensemble_{i}'] = (
                base_value + 
                dates.day + 
                i + 
                np.random.normal(0, 0.05, n_days)
            )
    
    df_forecast = pd.DataFrame(forecast_data)
    
    # Save test data
    test_data_dir = 'test_data'
    os.makedirs(test_data_dir, exist_ok=True)
    
    observed_path = os.path.join(test_data_dir, 'test_observed.csv')
    forecast_path = os.path.join(test_data_dir, 'test_forecast.csv')
    
    df_observed.to_csv(observed_path, index=False)
    df_forecast.to_csv(forecast_path, index=False)
    
    return observed_path, forecast_path

def run_tests():
    """Run a series of tests on the math_operations script"""
    print("Starting tests for math_operations.py")
    
    # Generate test data
    print("\n1. Generating test data...")
    observed_path, forecast_path = generate_test_data()
    print(f"Test data generated:\n - Observed: {observed_path}\n - Forecast: {forecast_path}")
    
    # Test cases
    test_cases = [
        {
            'name': "Basic test with default parameters",
            'args': f"--observed {observed_path} --forecast {forecast_path}"
        },
        {
            'name': "Test with custom window and history",
            'args': f"--observed {observed_path} --forecast {forecast_path} --window 10 --history 5"
        },
        {
            'name': "Test with date range",
            'args': f"--observed {observed_path} --forecast {forecast_path} --start-date 2025-01-15 --end-date 2025-02-15"
        }
    ]
    
    # Run tests
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Running test: {test['name']}")
        cmd = f"python math_operations.py {test['args']}"
        print(f"Command: {cmd}")
        
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Test passed")
                print("Output:", result.stdout)
            else:
                print("✗ Test failed")
                print("Error:", result.stderr)
        except Exception as e:
            print("✗ Test failed with exception:", str(e))
    
    # Validate results
    print("\nValidating latest results...")
    try:
        # Find the most recent output file
        output_files = [f for f in os.listdir('.') if f.startswith('forecast_analysis_')]
        if output_files:
            latest_output = max(output_files)
            df_result = pd.read_csv(latest_output)
            
            # Basic validation checks
            print(f"\nValidation of {latest_output}:")
            print(f"- Number of rows: {len(df_result)}")
            print(f"- Columns: {', '.join(df_result.columns)}")
            print(f"- Unique locations: {df_result['location'].unique()}")
            print(f"- Number of ensembles: {df_result['ensemble'].nunique()}")
            
            # Check if sqrt values make sense
            if 'value_sqrt' in df_result.columns:
                original_values = df_result['value']
                sqrt_values = df_result['value_sqrt']
                max_diff = max(abs(sqrt_values**2 - original_values))
                print(f"- Max difference between squared sqrt_values and original values: {max_diff:.6f}")
    
    except Exception as e:
        print("Error during validation:", str(e))

if __name__ == "__main__":
    run_tests()