


import xml.etree.ElementTree as ET
import xmltodict
import copy
import pandas as pd
import seaborn as sns
import numpy as np
import json
import os


import glob
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from sklearn.metrics import r2_score


def read_nodes_to_calibrate(directory):
    # Load the list from the JSON file
    with open(directory + 'original_Nodes_to_be_calibrated.json', 'r') as file:
        Nodes_to_be_calibrated = json.load(file)
    with open(directory + 'original_calibration_link.json', 'r') as file:
        calibration_link = json.load(file)
        
    return Nodes_to_be_calibrated,calibration_link



def concatenate_timeseries(directory, pattern, Nodes_to_be_calibrated):
    files = glob.glob(os.path.join(directory, pattern))
    files = [f.replace('\\','/') for f in files]
    
    all_simulated_timeseries = pd.DataFrame()
    # fig,ax = plt.subplots()
    for file in files:
        print(file)
        
        
        node = os.path.basename(file).split('_')[0]
        if node in Nodes_to_be_calibrated:
         
            print(node)


            # Use the file variable directly as the address
            with open(file, 'r') as xml_file_path:

                # Parse the XML file into a dictionary
                xml_dict = xmltodict.parse(xml_file_path.read())
            
                mylist = []

                for j in xml_dict['TimeSeries']['series']['event']:
                   
                    try:
                        mylist.append([j['@date']+' '+j['@time'],j['@value'],xml_dict['TimeSeries']['series']['header']['locationId']])
                    except:
                        print('exception detected')
                        pass
                mylist_df = pd.DataFrame(mylist, columns = ['time','value','location'])
                mylist_df['time'] = pd.to_datetime(mylist_df['time'])
                mylist_df['date'] = mylist_df['time'].dt.date
                mylist_df['value'] = mylist_df['value'].astype(float)
                mylist_df.set_index('time',inplace = True)
                print(mylist_df)
                df = mylist_df.resample('3H').agg({'value': 'mean', 'location': 'first'})
                
                print(df)
                fig, ax = plt.subplots()
                df.plot(ax = ax)
                ax.set_title(node)
                #df.set_index('time',inplace = True)
                plt.xticks(rotation=90)
                plt.tight_layout()
                plt.savefig(directory + node + '_rainfall.png')
              
                
                #print(df.pivot(index =  'date',columns = 'location', values = 'value').reset_index(level = 0))
                #df.plot(ax=ax,lw = 1, label=f"Ensemble Member {ensembleMemberIndex}")

                all_simulated_timeseries = pd.concat([all_simulated_timeseries,df])

    new_all_simulated_timeseries = all_simulated_timeseries.reset_index().drop_duplicates(subset=['time','location'], keep='last').set_index('time')
    return new_all_simulated_timeseries


#directory = 'D:/University of Texas Arlington/code_snippets/DataFromPixmlGeneral/Discharges/'
#directory = '/mnt/home/rgeressu/UTA_Automated_Calibration/UTA_calibration_files/Discharges/'
directory = '/mnt/home/rgeressu/UTA_Automated_Calibration/Obsered_Data/'
special_directory = '/mnt/home/rgeressu/UTA_Automated_Calibration/UTA_calibration_files/'

Nodes_to_be_calibrated,calibration_link = read_nodes_to_calibrate(special_directory)
Nodes_to_be_calibrated,calibration_link

# For Rainfall

pattern = str(f'*adjAORC.xml')
Observed_rainfall = concatenate_timeseries(directory, pattern,Nodes_to_be_calibrated).reset_index(level = 0)

df_Observed_rainfall = Observed_rainfall.pivot(index = 'time',columns = 'location', values = 'value').reset_index(level = 0)
df_Observed_rainfall.to_csv(special_directory + 'Observed_rainfall.csv')
fig, ax = plt.subplots()
df_Observed_rainfall.plot(x = 'time', ax = ax)

plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig(special_directory + 'all_observed_rainfalls' + '.png')

