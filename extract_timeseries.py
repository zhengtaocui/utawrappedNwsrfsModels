import re
from collections import defaultdict
from datetime import datetime, timedelta

def extract_timeseries(file_path):
    with open(file_path, 'r') as file:
        content = file.read()

    # Extract the number of timeseries
    num_timeseries = int(content.strip().split('\n')[0])

    # Regular expressions for matching the different line types
    header_pattern = re.compile(r'^\s*(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s*$')
    data_pattern = re.compile(r'^\s*(-?\d+\.?\d*)\s+(\d+)\s*$')

    timeseries = []
    current_series = None

    for line in content.strip().split('\n')[1:]:  # Skip the first line
        header_match = header_pattern.match(line)
        if header_match:
            if current_series:
                timeseries.append(current_series)
            name, type_, interval, num_points, measurement, unit = header_match.groups()
            current_series = {
                'name': name,
                'type': type_,
                'interval': int(interval),
                'num_points': int(num_points),
                'measurement': measurement,
                'unit': unit,
                'data': []
            }
        else:
            data_match = data_pattern.match(line)
            if data_match and current_series:
                value, date_time = data_match.groups()
                current_series['data'].append((float(value), date_time))

    if current_series:
        timeseries.append(current_series)

    return num_timeseries, timeseries




def recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime):
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    
    start_datetime = datetime.strptime(start_datetime, "%Y%m%d%H")
    end_datetime = datetime.strptime(end_datetime, "%Y%m%d%H")

    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")

        for ts in timeseries:
            filtered_data = [
                (value, date_time) for value, date_time in ts['data']
                if start_datetime <= datetime.strptime(date_time, "%Y%m%d%H") <= end_datetime
            ]

            if filtered_data:
                outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {len(filtered_data)} {ts['measurement']} {ts['unit']}\n")
                for value, date_time in filtered_data:
                    outfile.write(f"{value:.6f} {date_time}\n")

    print(f"File recreated with time limits and saved to {output_file_path}")



def transform_to_reverse_cumulative(timeseries, horizon_days):
    def parse_datetime(date_str):
        return datetime.strptime(date_str, "%Y%m%d%H")

    def format_datetime(dt):
        return dt.strftime("%Y%m%d%H")

    transformed_timeseries = []

    for ts in timeseries:
        daily_data = defaultdict(list)
        
        # Group data by day
        for value, date_time in ts['data']:
            day = parse_datetime(date_time).date()
            daily_data[day].append((value, date_time))

        # Sort days
        sorted_days = sorted(daily_data.keys())

        transformed_data = []
        for i, day in enumerate(sorted_days):
            future_days = sorted_days[i:i+horizon_days]
            reverse_cumulative = sum(
                value
                for future_day in future_days
                for value, _ in daily_data[future_day]
            )
            
            # Use the first timestamp of the day for the transformed data
            transformed_data.append((reverse_cumulative, daily_data[day][0][1]))

        transformed_ts = ts.copy()
        transformed_ts['data'] = transformed_data
        transformed_ts['num_points'] = len(transformed_data)
        transformed_timeseries.append(transformed_ts)

    return transformed_timeseries

# Usage example
def recreate_file_with_reverse_cumulative(input_file_path, output_file_path, horizon_days):
    num_timeseries, timeseries = extract_timeseries(input_file_path)
    transformed_timeseries = transform_to_reverse_cumulative(timeseries, horizon_days)

    with open(output_file_path, 'w') as outfile:
        outfile.write(f"{num_timeseries}\n")

        for ts in transformed_timeseries:
            outfile.write(f"  {ts['name']} {ts['type']}  {ts['interval']}   {ts['num_points']} {ts['measurement']} {ts['unit']}\n")
            for value, date_time in ts['data']:
                outfile.write(f"{value:.6f} {date_time}\n")

    print(f"File recreated with reverse cumulative values and saved to {output_file_path}")


if __name__ == "__main__":

    # Usage
    file_path = r'./testData/LRI2res/ts.txt'
    num_timeseries, timeseries = extract_timeseries(file_path)

    # print(f"Number of timeseries: {num_timeseries}")
    # print('timeseries')
    # print(timeseries)
    timeseries_data = []
    print(f"Number of timeseries: {num_timeseries}")
    for ts in timeseries:
        # print(f"\nTimeseries: {ts['name']}")
        # print(f"Type: {ts['type']}")
        # print(f"Interval: {ts['interval']}")
        # print(f"Number of points: {ts['num_points']}")
        # print(f"Measurement: {ts['measurement']}")
        # print(f"Unit: {ts['unit']}")
        # print(f"First 5 data points: {ts['data'][:5]}")
        timeseries_data.append('_'.join([ts['name'], ts['type']]))
    for t in timeseries_data:
        print(t)
    # # Usage
    # input_file_path = r'./testData/mmdn6grl/ts.txt'
    # output_file_path = r'./testData/mmdn6grl/ts_filtered.txt'
    # start_datetime = "2008040600"  # Example start date and time (YYYYMMDDHH)
    # end_datetime = "2008041100"    # Example end date and time (YYYYMMDDHH)

    # recreate_file_with_time_limits(input_file_path, output_file_path, start_datetime, end_datetime)

    # # You can still use the original extract_timeseries function if needed
    # num_timeseries, timeseries = extract_timeseries(input_file_path)
    # print(f"Number of timeseries in original file: {num_timeseries}")

    # # Example usage
    # input_file_path = r'./testData/mmdn6grl/ts.txt'
    # output_file_path = r'./testData/mmdn6grl/ts_reverse_cumulative.txt'
    # horizon_days = 7  # Set the horizon for reverse cumulative calculation

    # recreate_file_with_reverse_cumulative(input_file_path, output_file_path, horizon_days)