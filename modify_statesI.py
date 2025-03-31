import os
import random

def parse_statesI_value(val):
    try:
        if '.' in val:
            return float(val)
        else:
            return int(val)
    except ValueError:
        return val

def modify_statesI_value(value, percentage):
    modified_value = value * (1 + (random.uniform(-percentage, percentage) / 100))
    if isinstance(value, float):
        precision = len(str(value).split('.')[1])
        return round(modified_value, precision)
    return modified_value
def get_statesI_dict(file_path):
    data_dict = {}

    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("//"):
                    continue
                if "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()
                    data_dict[key] = parse_statesI_value(value)
    else:
        print("File not found:", file_path)

    RESERVOIRS_LIST = ['PCT','BLNT2','BLN','STI','GGL','GNG']
    INFLOW_SITES_LIST = ['BLNT2','GNGT2','GGLT2','STIT2','PCTT2']
    # Lists from get_set_statesI.py
    # VARS_related_to_Reservoir_INITIALPOOLs = [k for k in data_dict.keys() if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
    # VARS_related_to_Reservoir_other = [k for k in data_dict.keys() if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] != 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Nodes = [k for k in data_dict.keys() if k.split('_')[0] == 'NODE' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Lookups = [k for k in data_dict.keys() if k.split('_')[0] == 'LOOKUP3' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_SETWITHDRAW = [k for k in data_dict.keys() if k.split('_')[0] == 'SETWITHDRAW' and k.split('_')[0]  and 'BLEND' not in k.split('_')[-1]]
    VARS_related_to_Reservoir_INITIALPOOLs = []
    VARS_related_to_Reservoir_other = []
    for k in data_dict.keys():
        if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL':
            VARS_related_to_Reservoir_INITIALPOOLs.append(k)
            print(k,'    ',data_dict[k])
        elif k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST:
            VARS_related_to_Reservoir_other.append(k)
            print(k,'    ',data_dict[k])
    # related to LAGK'
    LAKG_KEYS =  {k:v for k,v in data_dict.items() if len(k.split('_')) > 1}
    VARS_related_to_LAGK = []
    node_keys_sorted = sorted(
        [k for k in LAKG_KEYS.keys() if k.split('_')[1] == 'LAGK' and k.split('_')[0] in INFLOW_SITES_LIST and 'BLEND' not in k.split('_')[-1]],
        key=lambda k: k.split('_')[0]
    )
    for k in node_keys_sorted:
        VARS_related_to_LAGK.append(k)

    var_dict = {
    0: VARS_related_to_Reservoir_INITIALPOOLs,
    1: VARS_related_to_Reservoir_other,
    2: VARS_related_to_Nodes,
    3: VARS_related_to_Lookups,
    4: VARS_related_to_LAGK,
    5: VARS_related_to_SETWITHDRAW
    }
    return data_dict, var_dict



def statesI_randomizer(data_dict, var_dict,percentage, vars_idx, internal_range,output_directory):

    var_list = var_dict[vars_idx]
    for j in range(internal_range):
        for var in var_list:
            print('input',var, '    ', data_dict[var])
            data_dict[var] = modify_statesI_value(data_dict[var], percentage)
            print('output',var, '    ', data_dict[var])
        print(f'{vars_idx}---------')
            # Write modified values to a new statesI.txt file
        output_file_path = os.path.join(output_directory, f"statesI_modified_{vars_idx*10+j}.txt")

        with open(output_file_path, 'w') as f:
            for key, value in data_dict.items():
                f.write(f"{key}={value}\n")

        print(f"Modified statesI.txt file has been written to {output_file_path}")


if __name__ == "__main__":
    file_path = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/statesI.txt"
    output_directory = "/data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/testData/LRI2res_sequential/"
    data_dict, var_dict = get_statesI_dict(file_path)
    # Modify values by a given percentage
    percentage = 50  # Example percentage
    multiples  = 10
    vars_idx = 0
    statesI_randomizer(data_dict, var_dict,percentage, vars_idx, multiples,output_directory)

