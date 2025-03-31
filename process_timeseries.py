import pandas as pd

def process_timeseries_file(file_content):
    # Initialize lists to store the data
    data = []
    
    # Process each line
    for line in file_content.split('\n'):
        # Skip empty lines or lines starting with #
        line = line.strip()
        if not line or line.startswith('#'):
            continue
            
        # Skip header and footer lines
        if line.startswith('TIMESERIES') or line.startswith('ENDTIMESERIES') or line.startswith('TIMESTEP'):
            continue
            
        # Split the line into parts
        parts = line.split()
        
        if len(parts) >= 5:  # Make sure we have at least the required columns
            input_output = parts[0]
            node = parts[1]
            datatype = parts[2]
            interval = parts[3]
            alias = parts[4]
            
            # Check for comments (anything after #)
            comment = ''
            line_str = ' '.join(parts[5:])  # Join remaining parts
            if '#' in line_str:
                comment = line_str[line_str.index('#')+1:].strip()
            
            # Add to data
            data.append({
                'input_output': input_output,
                'node': node,
                'datatype': datatype,
                'interval': interval,
                'alias': alias,
                'comments': comment
            })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    return df

# Example usage:
if __name__ == "__main__":
    # Read the file content (replace with actual file path)
    with open('your_timeseries_file.txt', 'r') as file:
        content = file.read()
    
    # Process the content
    df = process_timeseries_file(content)
    
    # Display the result
    print(df)
    
    # Optionally save to CSV
    # df.to_csv('timeseries_processed.csv', index=False)