import re
import os


def parse_params(file_path):
    params = {}
    current_component = None
    current_method = None
    timeseries_mapping = {}
    print(f"Parsing params file: {file_path}")
    with open(file_path, 'r') as file:
        lines = file.readlines()
        for line in lines:
            line = line.strip().upper()
            if line.startswith('RESERVOIR') or line.startswith('NODE') or line.startswith('REACH'):
                current_component = line.split()[1]
                params[current_component] = {'type': line.split()[0], 'methods': {}}
                print(f"New component: {current_component}")
            elif line.startswith('TIMESERIES'):
                parts = line.split()
                if len(parts) >= 3:
                    timeseries_name = parts[1]
                    component_name = parts[2]
                    timeseries_mapping[timeseries_name] = component_name
                    print(f"Mapped timeseries {timeseries_name} to component {component_name}")
            elif line.startswith('SETWITHDRAW') or line.startswith('SETRELEASE') or line.startswith('SETELEVATION'):
                current_method = line.split()[0]
                method_name = line.split()[1]
                params[current_component]['methods'][method_name] = {'type': current_method, 'values': {}}
                print(f"New method for {current_component}: {current_method} {method_name}")
            elif current_component and current_method:
                match = re.match(r'(\w+)\s+([\d.]+)', line)
                if match:
                    key, value = match.groups()
                    params[current_component]['methods'][method_name]['values'][key] = value
                    print(f"Added method value: {key} = {value}")
                elif line.strip() == 'END' + current_method:
                    current_method = None
                    print(f"End of method {current_method}")
            elif current_component:
                match = re.match(r'(\w+)\s+([\d.]+)', line)
                if match:
                    key, value = match.groups()
                    params[current_component][key] = value
                    print(f"Added component value: {key} = {value}")
    print("Finished parsing params")
    return params, timeseries_mapping

def parse_output(file_path, timeseries_mapping):
    output = {}
    current_timeseries = None
    print(f"Parsing output file: {file_path}")
    with open(file_path, 'r') as file:
        lines = file.readlines()
        for line in lines:
            line = line.strip().upper()
            parts = line.split()
            if len(parts) >= 2 and parts[0] in timeseries_mapping:
                current_timeseries = parts[0]
                component = timeseries_mapping[current_timeseries]
                if component not in output:
                    output[component] = {}
                print(f"New timeseries in output: {current_timeseries} for component {component}")
            elif current_timeseries and len(parts) == 2:
                key, value = parts
                component = timeseries_mapping[current_timeseries]
                output[component][key] = value
                print(f"Added output value for {component}: {key} = {value}")
    print("Finished parsing output")
    return output

def generate_statesI(params, output, file_path):
    print(f"Generating statesI file: {file_path}")
    with open(file_path, 'w') as file:
        for component, values in params.items():
            print(f"Processing component: {component}")
            file.write(f'{values["type"]} {component}\n')
            for key, value in values.items():
                if key != 'methods':
                    if component in output and key in output[component]:
                        file.write(f'{key} {output[component][key]}\n')
                        print(f"Writing output value: {key} = {output[component][key]}")
                    else:
                        file.write(f'{key} {value}\n')
                        print(f"Writing param value: {key} = {value}")
            if 'methods' in values:
                for method, method_values in values['methods'].items():
                    print(f"Processing method: {method}")
                    file.write(f'{method_values["type"]} {component} {method}\n')
                    for key, value in method_values['values'].items():
                        file.write(f'{key} {value}\n')
                        print(f"Writing method value: {key} = {value}")
                    file.write(f'END{method_values["type"]}\n')
    print("Finished generating statesI file")



if __name__ == "__main__":

    # Define your parameters
    # basin = 'mmdn6grl'  # or any other basin from your testData folder
    basin = 'LRI2res'

    base_folder = f'./testData/{basin}_sequential_ensemble/'
    ts_input_file_path = os.path.join(base_folder, 'ts_original.txt')

    # Paths to the files
    params_file = os.path.join(base_folder,'params.txt')
    output_file = os.path.join(base_folder,'output.txt')
    statesI_file = os.path.join(base_folder,'statesI_from_python.txt')

    # Parse the files
    print("Starting to parse files")
    params, timeseries_mapping = parse_params(params_file)
    output = parse_output(output_file, timeseries_mapping)

    # # Add these debug print statements before calling generate_statesI
    print("Components in params:", list(params.keys()))
    print("Components in output:", list(output.keys()))

    # # Generate the statesI.txt file
    # print("Starting to generate statesI file")
    # generate_statesI(params, output, statesI_file)
    # print("Script execution completed")