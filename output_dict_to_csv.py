import json
import pandas as pd
import ast

# Filepath to the JSON file
file_path = '/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO_Jan27/resj/archive/output_timeseries_summary.txt'

# Read the JSON data from the file
with open(file_path, 'r') as file:
    data = json.load(file)

# Convert the JSON data to a pandas DataFrame
rows = []
for key, value in data.items():
    for sub_key, sub_value in value.items():
        first_data_point = ast.literal_eval(sub_value['First data point'])[0][0]
        last_data_point = ast.literal_eval(sub_value['Last data point'])[0][0]
        row = {
            'ID': key,
            'Metric': sub_key,
            'Start Date': sub_value['Start Date'],
            'First Data Point': first_data_point,
            'Last Data Point': last_data_point,
            'Number of Points': sub_value['Number of Points'],
            'Interval': sub_value['Interval']
        }
        rows.append(row)

df = pd.DataFrame(rows)

# Display the DataFrame
print(df)

# Optionally, save the DataFrame to a CSV file
df.to_csv('output_timeseries_summary.csv', index=False)