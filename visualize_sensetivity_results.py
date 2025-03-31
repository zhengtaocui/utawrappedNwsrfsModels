import pandas as pd
import os
from pandas.plotting import parallel_coordinates
import matplotlib.pyplot as plt

folder = './archive_LRI2res_sensitivity/'
file = 'modified_data.csv'
df = pd.read_csv(os.path.join(folder,file))
print(df.columns)
COLUMNS = df.columns.to_list()
print(df.head())


RESERVOIRS_LIST = ['PCT','BLNT2','BLN','STI','GGL','GNG']
INFLOW_SITES_LIST = ['BLNT2','GNGT2','GGLT2','STIT2','PCTT2']
# Lists from get_set_statesI.py
VARS_related_to_Reservoir_INITIALPOOLs = [k for k in COLUMNS if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
VARS_related_to_Reservoir_other = [k for k in COLUMNS if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] != 'INITIALPOOL' and 'BLEND' not in k.split('_')[-1]]
VARS_related_to_Nodes = [k for k in COLUMNS if k.split('_')[0] == 'NODE' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
VARS_related_to_Lookups = [k for k in COLUMNS if k.split('_')[0] == 'LOOKUP3' and k.split('_')[1] in RESERVOIRS_LIST and len(k.split('_')) > 2 and 'BLEND' not in k.split('_')[-1]]
VARS_related_to_SETWITHDRAW = [k for k in COLUMNS if k.split('_')[0] == 'SETWITHDRAW' and k.split('_')[0]  and 'BLEND' not in k.split('_')[-1]]
VARS_related_to_Reservoir_INITIALPOOLs = []
VARS_related_to_Reservoir_other = []
for i,k in enumerate(COLUMNS):
    if k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST and k.split('_')[2] == 'INITIALPOOL':
        VARS_related_to_Reservoir_INITIALPOOLs.append(k)
        print(k,'    ',COLUMNS[i])
    elif k.split('_')[0] == 'RESERVOIR' and k.split('_')[1] in RESERVOIRS_LIST:
        VARS_related_to_Reservoir_other.append(k)
        print(k,'    ',COLUMNS[i])
# related to LAGK'
LAKG_KEYS =  {k for k in COLUMNS if len(k.split('_')) > 1}
VARS_related_to_LAGK = []
node_keys_sorted = sorted(
    [k for k in LAKG_KEYS if k.split('_')[1] == 'LAGK' and k.split('_')[0] in INFLOW_SITES_LIST and 'BLEND' not in k.split('_')[-1]],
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
5: VARS_related_to_SETWITHDRAW,
6: VARS_related_to_Reservoir_INITIALPOOLs
}


# print(var_dict)

# for i,j in df.iterrows():
#     k = i % 6
#     df_v = df[var_dict[k]]
#     print(df_v.head())
#     print('----------')

def plot_parallel_axis(df, var_dict):
    """
    Creates a parallel axis plot from the dataframe 'df'.
    For each row, computes k = i % 6 and selects columns specified in var_dict[k].
    The selected values are then stored along with a group label for plotting.
    """
    rows = []
    for i, (_, row) in enumerate(df.iterrows()):
        k = i % 6
        if k in var_dict:
            try:
                subset = row[var_dict[k]]
            except Exception as e:
                print(f"Error retrieving columns for row {i} group {k}: {e}")
                continue
            data = subset.to_dict()
            data['group'] = f"Group {k}"
            rows.append(data)
    if not rows:
        print("No data available for parallel axis plot")
        return
    plot_df = pd.DataFrame(rows)
    try:
        parallel_coordinates(plot_df, 'group', colormap='viridis')
        plt.title("Parallel Axis Plot")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('parallel_axis_plot.png')
        plt.show()
    except Exception as e:
        print("Error creating parallel axis plot:", e)

result_columns= df.columns[-20:]
result_columns= [c for c in result_columns if 'Min' not in c]

j = 6
print(j)
var_columns = var_dict[j]
print('var_columns:',var_columns)
var_columns.extend(result_columns)
df_ = df.loc[df.index % j == 0, var_columns]

print('result_columns:',result_columns)

print(df_.columns)
print(df_.shape)
print('____________')

# Normalize the data for the selected columns (min-max normalization):
df_norm = df_.copy()
for col in var_columns:
    min_val = df_norm[col].min()
    max_val = df_norm[col].max()
    df_norm[col] = (df_norm[col] - min_val) / (max_val - min_val)

for r in var_dict[j]:
    try:
        plt.figure(figsize=(16,12))
        parallel_coordinates(df_norm, r, colormap='viridis')
        plt.title("Normalized Parallel Axis Plot")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(f'parallel_axis_plot_normalized_{j}_{r}.png')
        plt.show()
    except Exception as e:
        print(f"Error creating parallel axis plot for {r}: {e}")

# Example usage after your data preparation:
# plot_parallel_axis(df, var_dict)
