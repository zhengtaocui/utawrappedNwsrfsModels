'''
Purpose:

  The script can be used to automate the calibration of SAC-SMA models in the HEFS SA system
  by applying the cheat-sheet used by the WGRFC to change the SAC-SMA model parameters for each watershed
  based on the performance of the model forecasts for several stream gauge locations

    
  Author: 
      Robel Tilaye Geressu (Ph.D)
  Date: 
      April 12 2024
  email: 
      robel.geressu@uta.edu
      robtilaye@gmail.com
'''


import xml.etree.ElementTree as ET
import xmltodict
import copy
import pandas as pd

import numpy as np
import json
import os
import shutil

import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.metrics import r2_score
from sklearn.preprocessing import MinMaxScaler

from pathlib import Path
import subprocess

import csv
import pyautogui
import math

import mmap
import time
import sys
import threading


import networkx as nx
from dicttoxml import dicttoxml


import glob
import matplotlib.pyplot as plt
import termplotlib as tpl

from datetime import datetime, timedelta
from sklearn.metrics import r2_score
from permetrics.regression import RegressionMetric
import hydroeval as he

import pareto

# In[258]:

def get_current_datetime():
    """
    Runs the 'date' command to get the current date and time from the Linux terminal.

    Returns:
        datetime: The current date and time.
    """
    try:

        result = subprocess.run(['date', '+%a %b %d %H:%M:%S %Z %Y'], capture_output=True, text=True)
        current_datetime_str = result.stdout.strip()
        return datetime.strptime(current_datetime_str, '%a %b %d %H:%M:%S %Z %Y')
        
    except subprocess.CalledProcessError as e:
        print(f"Error executing 'date': {e}")
        return None
        




def run_vim_and_get_last_xml_file_written(filename):
    print(' *** in run_vim_and_get_last_xml_file_written ***')

    print('     ', filename)

    try:
        result = subprocess.run(['vim',  filename], capture_output=True, text=True)
        
        output_lines = result.stdout.splitlines()
        print('output_lines', output_lines)

        for line in output_lines:

            print('     ' , line) 

               
        return 

    except subprocess.CalledProcessError as e:
        print(f"Error executing 'grep': {e}")
        return None
        
def run_grep_and_get_last_log_message_occurence(filename, pattern):
    print(' *** in run_grep_and_get_last_log_message_occurence ***')

    print('    ', pattern)
    print('     ', filename)

    try:
        result = subprocess.run(['grep', pattern, filename], capture_output=True, text=True)
        
        output_lines = result.stdout.splitlines()
        print('output_lines', output_lines)
        message_times = []
        for line in output_lines:
            # Extract the timestamp from the line (assuming it's in the format provided)
            timestamp_str = ' '.join(line.split(' ')[:2])  # Assuming timestamp is the first part of the line
            print('     ' , 'timestamp_str', timestamp_str)

            
            try:
                line_datetime = datetime.strptime(timestamp_str, "%m-%d-%Y %H:%M:%S") # Adjust format as needed
                print('     ' , 'line_datetime', line_datetime)
                message_times.append(line_datetime)

            except ValueError:
                pass  # Ignore lines without valid timestamps
        print('message_times', message_times)
        sorted_message_times = sorted(message_times)
        print('sorted_message_times')
        print(sorted_message_times)
        if len(sorted_message_times) > 0:
                
          print(' first message in log @: ', sorted_message_times[0])
          print(' last message in log @: :  ', sorted_message_times[-1])
                
        return sorted_message_times[-1]

    except subprocess.CalledProcessError as e:
        print(f"Error executing 'grep': {e}")
        return None
               
def run_grep_and_get_output_after_datetime(filename, pattern, recent_past_log_date):
    if is_debug_mode:
        print('       **** in run_grep_and_get_output_after_datetime ****')
    """
    Runs the 'grep' command on a file and returns the output line occurring after the input datetime.

    Args:
        filename (str): The name of the file to search.
        pattern (str): The search pattern to look for.
        input_datetime (datetime): The reference datetime.

    Returns:
        str or None: The first line containing the specified pattern occurring after the input datetime,
                     or None if no such line is found.
    """
    try:
        result = subprocess.run(['grep', pattern, filename], capture_output=True, text=True)
        output_lines = result.stdout.splitlines()

        for line in output_lines:
            # Extract the timestamp from the line (assuming it's in the format provided)
            timestamp_str = ' '.join(line.split(' ')[:2])  # Assuming timestamp is the first part of the line

            try:

                line_datetime = datetime.strptime(timestamp_str, "%m-%d-%Y %H:%M:%S")
                print('--- datetime during current iteration',type(line_datetime),line_datetime)
                print('--- recent_past_log_date before the current iteration run started)',type(recent_past_log_date), recent_past_log_date)
                if line_datetime > recent_past_log_date:
                    return line
            except ValueError:
                pass  # Ignore lines without valid timestamps

        # If no matching line is found after the input datetime
        return None
    except subprocess.CalledProcessError as e:
        if is_debug_mode:
            print(f"Error executing 'grep': {e}")
        return None

#node = 'aait2'

def read_ParamsToChange(directory,params_tochang_file):
    
    ParamsToChange = pd.read_csv(directory + params_tochang_file)
    return ParamsToChange



# In[259]:


def read_nodes_to_calibrate(directory):
    # Load the list from the JSON file
    with open(directory + 'Nodes_to_be_calibrated.json', 'r') as file:
        Nodes_to_be_calibrated = json.load(file)
    with open(directory + 'calibration_link.json', 'r') as file:
        calibration_link = json.load(file)
        
    return Nodes_to_be_calibrated,calibration_link
def concatenate_timeseries(directory, pattern,min_date,max_date):

    files = glob.glob(os.path.join(directory, pattern))

    files = [f.replace('\\','/') for f in files]
    # the following params should go in the concatenated_timeseries function
    # to reduce the computation need on reading the number of xml file need to be read (to avoid the cold state warm up period)
    # min_date, max_date
    
    #files = [f for f in files if (int(f.split('.')[1][:4]) >= min_date and int(f.split('.')[1][:4]) <= max_date)]
    
    #give time for the Delft FEWS to start generating exports
    time.sleep(5)
    all_simulated_timeseries = pd.DataFrame()
    
    for file in files:
        #print(file)
        node = os.path.basename(file).split('_')[0]
        file_name = os.path.basename(file)
        rest_of_file_name = '_'.join(os.path.basename(file).split('_')[1:])
        '''print(node,rest_of_file_name)
        print()'''
        # Use the file variable directly as the address
        with open(file, 'r') as xml_file_path:

            # Parse the XML file into a dictionary
            xml_dict = xmltodict.parse(xml_file_path.read())

            mylist = []
            
            #ensembleMemberIndex = xml_dict['TimeSeries']['series']['header']['ensembleMemberIndex']
            for j in xml_dict['TimeSeries']['series']['event']:
                #print(j['@date'],j['@time'],j['@value'])

                mylist.append([j['@date']+' '+j['@time'],j['@value'],xml_dict['TimeSeries']['series']['header']['locationId'],file_name])
            mylist_df = pd.DataFrame(mylist, columns = ['time','value','location','file'])


        all_simulated_timeseries = pd.concat([all_simulated_timeseries,mylist_df])
        
    all_simulated_timeseries['time'] = pd.to_datetime(all_simulated_timeseries['time'])
    all_simulated_timeseries['date'] = all_simulated_timeseries['time'].dt.date
    all_simulated_timeseries['value'] = all_simulated_timeseries['value'].astype(float)
    #all_simulated_timeseries.reset_index(inplace = True)
    all_simulated_timeseries['time'] = pd.to_datetime(all_simulated_timeseries['time'])

    all_simulated_timeseries = all_simulated_timeseries[(all_simulated_timeseries['time'] >= min_date) & (all_simulated_timeseries['time'] <= max_date)]
    #all_simulated_timeseries.set_index('time', inplace = True)
    

    all_simulated_timeseries.drop_duplicates(subset = ['time','location'], keep = 'first',inplace = True)
    #all_simulated_timeseries.set_index('time', inplace = True)
  
 
    streamflow_at_all_locations = all_simulated_timeseries.pivot(index = 'time', columns = 'location',values = 'value').reset_index(level = 0)
    streamflow_at_all_locations['time'] = pd.to_datetime(streamflow_at_all_locations['time'])
    streamflow_at_all_locations.set_index('time', inplace = True)
    print('streamflow_at_all_locations')
    print(streamflow_at_all_locations)
 

        
    return streamflow_at_all_locations



def comput_Kling_Gupta(y_true, y_pred):
    evaluator = RegressionMetric(y_true, y_pred)
    try:
        kge_value = evaluator.kling_gupta_efficiency()
    except:
        kge_value = -999
    return kge_value
    
def compute_msof(observed_flow, simulated_flow, scales,p,peak_start_date,peak_end_date,drought_start_date,drought_end_date):

    """
    Computes the Multi-Scale Objective Function (MSOF) between observed and simulated time series.

    Args:
        observed_flow: Observed time series data.
        simulated_flow: Simulated time series data.
        scales (list): List of aggregation scales (e.g., [1, 2, 3, 4]).

    Returns:
        float: MSOF value.
    """
    msof = 0.0
    # n = len(scales)
    # Resample the observed and simulated time series to daily, weekly, monthly and yearly time series
    simulated_flow_daily  = simulated_flow.resample('D').mean() 
    simulated_flow_weekly = simulated_flow.resample('W').mean() 
    simulated_flow_monthly = simulated_flow.resample('M').mean() 
    simulated_flow_yearly  = simulated_flow.resample('Y').mean() 
    

    observed_flow_daily  = observed_flow.resample('D').mean() 
    observed_flow_weekly = observed_flow.resample('W').mean() 
    observed_flow_monthly = observed_flow.resample('M').mean() 
    observed_flow_yearly  = observed_flow.resample('Y').mean()
    
    
    simulated = [simulated_flow,simulated_flow_daily,simulated_flow_weekly,simulated_flow_monthly,simulated_flow_yearly] 
    observed = [observed_flow,observed_flow_daily,observed_flow_weekly,observed_flow_monthly,observed_flow_yearly]
    
    # Calculate observed time series standard deviations
    observed_std_3hourly = observed_flow.std()
    observed_std_daily = observed_flow_daily.std()
    observed_std_weekly = observed_flow_weekly.values.std()
    observed_std_monthly = observed_flow_monthly.std()
    observed_std_yearly = observed_flow_yearly.std()
    observed_std = [observed_std_3hourly,observed_std_daily,observed_std_weekly,observed_std_monthly ,observed_std_yearly]


    '''
    print('observed_flow')
    print(observed_flow)
        
    print('observed_std_3hourly')
    print(observed_std_3hourly)
    '''
    
    for k in scales:
        simulated_k = simulated[k]
        observed_k = observed[k]
        '''
        print(k)
        print('simulated_k',simulated_k)
        
        print('observed_k',observed_k) 
        print('observed_std[k]',observed_std[k]) 
        '''
     
            
        if Display_plot_on_terminal:

            fig =  tpl.figure()
            fig.plot(simulated_k,label = 'simulated',color = 'r')
            fig.plot(observed_k,label = 'observed',color = 'b')
            fig.set_xlabel('Time')
            fig.set_ylabel('Flow (CFS)')
            fig.set_title(['Original','Daily','Weely','Monthly','Annual'][k])
            fig.xticks(rotation=90)
            #fig.legend(bbox_to_anchor=(0.7, 1), loc='right', borderaxespad=0, ncol=1, fancybox=True, shadow=True, title='Solution type')
        
        
        # Calculate standard deviation at scale k
        rk = observed_std[1]/observed_std[k]
        diff = pd.DataFrame()
   
        # Calculate the squared difference between observed and simulated flows
        diff['value'] = observed_k - simulated_k
        diff['squared'] = diff['value'].apply(lambda x:  x**2)

        
        # Weight each term by the inverse of the standard deviation
        weighted_term = diff['squared'].sum() / rk
        #print(k,rk,diff['squared'].sum(),weighted_term)
        #print('----')
        # Sum up the terms for each scale
        msof += weighted_term

    return math.sqrt(msof)


def calculate_pbias(observed, simulated):

    # Calculate the numerator (sum of differences)
    numerator = np.sum(simulated - observed)

    # Calculate the denominator (sum of observed values)
    denominator = np.sum(observed)
    
    # Compute PBIAS
    pbias = 100 * (numerator / denominator)
    if is_debug_mode:
        print('numerator ',' denominator',' pbias',numerator , denominator,pbias)
    
    return pbias
    


# USage
    
'''
pbias_value = calculate_pbias(observed_data, simulated_data)
print(f"Percent Bias (PBIAS): {pbias_value:.2f}%")

'''

def calc_performance_metrics_in_specific_time_frame(observed_flow,simulated_flow,p,is_debug_mode,min_date,max_date):
    #if is_debug_mode:
    print(' ------ in calc_performance_metrics_in_specific_time_frame --------')
            
    metrics = []
    nudge_direction = []
    time_series_dict = {}

    for location in Nodes_to_be_calibrated:
        
        print('Working on location ', location)
        observed_data = pd.DataFrame()
        simulated_data = pd.DataFrame()
        
        
        #observed_data['value'] = observed_flow[location]

        tempData = pd.DataFrame()
        tempData['observed'] = observed_flow[location]
        tempData['simulated'] = simulated_flow[location]        
        tempData.index = observed_flow.index   
        '''
        print('1 == tempData')
        print(tempData)
        '''
        tempData = tempData.dropna()
           
        min_time = tempData.index.min()
        max_time = tempData.index.max()
        
        simulated_data = tempData['simulated']
        observedd_data = tempData['observed'] 
        
        observed_data.index = tempData.index
     
 
        simulated_data.index = tempData.index
        
                
        tempData_ = tempData.loc[tempData['observed'] > tempData['observed'].mean(),:]
        simulated_data_ = tempData_['simulated']
        observed_data_ = tempData_['observed'] 
        '''print('2 ==  tempData')
        print(tempData_)
        print('2 == observed_data')
        print(observed_data_)'''
        '''        
        min_time = max(simulated_flow.index.min(),observed_data.index.min())
        max_time = min(simulated_flow.index.max(),observed_data.index.max())

        observed_data = observed_data[(observed_data.index >= min_date) & (observed_data.index <= max_date)] 
        simulated_data = simulated_data[(simulated_data.index >= min_date) & (simulated_data.index <=  max_date)]
        '''
        simulated_data = tempData['simulated']
        observed_data = tempData['observed'] 
        
        observed_data = observed_data.loc[min_date:max_date] 
        simulated_data = simulated_data.loc[min_date:max_date] 

        print()
        print('min_time',min_time)
        print('max_time', max_time)
        print()
                 
                
 

        
        observed_data_for_msof = observed_data.copy()
        simulated_data_for_msof = simulated_data.copy()
         
        '''print('3 == observed_data',observed_data)
        print('3 == observed_data',observed_data)  '''
          
        Kling_Gupta_efficiency = comput_Kling_Gupta(observed_data_for_msof.values, simulated_data_for_msof.values)
        #print('done with Kling Gupta')
        if is_debug_mode:   
            print('location : ',location)
            print('observed_data')
            print(observed_data)
            print('simulated_data')
            print(simulated_data)
            
        #df_simulated  = simulated_data.resample('D').mean() 
        time_series_dict[location] = list(simulated_data.resample('D').mean())
        #print(time_series_dict)
        
        #df_observed  = observed_data.resample('D').mean()
    
    
       
        peak_value = observed_data.max()
        peak_date = observed_data[observed_data == peak_value].index.date[0]
        '''df_observed.reset_index(inplace = True)
        df_simulated.reset_index(inplace = True)'''
    
        '''df_observed['date'] = pd.to_datetime(df_observed['time'])
        df_simulated['date'] = pd.to_datetime(df_simulated['time'])'''
        
        peak_start_date = peak_date - timedelta(days = 5)
        peak_end_date = peak_date + timedelta(days = 5)
        
        if is_debug_mode:
            print(' peak_start_date : ', peak_start_date)
            print(' peak_end_date   : ', peak_end_date)
            print(' peak_value      : ', peak_value  , ' CFS')
    
        observed_timeseries_for_peak = observed_data.loc[peak_start_date:peak_end_date]
        simulated_timeseries_for_peak = simulated_data.loc[peak_start_date:peak_end_date]
        #[df_observed['date'].apply(lambda x: pd.Timestamp(x).date() >= peak_start_date)]
        #simulated_timeseries_for_peak = df_simulated[df_simulated['date'].apply(lambda x: pd.Timestamp(x).date() >= peak_start_date)]
            
       
    
        difference_in_peak = observed_timeseries_for_peak.max() - simulated_timeseries_for_peak.max()
    
        df_observed_after_peak = observed_data.loc[peak_date + timedelta(days = 10):]
        df_simulated_after_peak = simulated_data.loc[peak_date + timedelta(days = 10):]
        
            

    
        drought_value = df_observed_after_peak.min()
        drought_date = df_observed_after_peak[df_observed_after_peak == drought_value].index[0]
    
    
        drought_start_date = pd.to_datetime(drought_date - timedelta(days = 5))
        drought_end_date = pd.to_datetime(drought_date + timedelta(days = 25))
        
        if is_debug_mode:
            print(' Low Flow period start_date : ', drought_start_date)
            print(' Low Flow Period end_date   : ', drought_end_date)
        
        df_observed_after_peak.index = pd.to_datetime(df_observed_after_peak.index)
        df_simulated_after_peak.index = pd.to_datetime(df_simulated_after_peak.index)
    
        # Create a boolean mask
        mask_observed = (df_observed_after_peak.index >= drought_start_date) & (df_observed_after_peak.index <= drought_end_date)
        mask_simulated = (df_simulated_after_peak.index >= drought_start_date) & (df_simulated_after_peak.index <= drought_end_date)
    
        # Select the sub-Series
        observed_timeseries_for_drought = df_observed_after_peak.iloc[mask_observed]
        simulated_timeseries_for_drought = df_simulated_after_peak.iloc[mask_simulated]
    
        difference_in_drought= observed_timeseries_for_drought.min() - simulated_timeseries_for_drought.min()
        
        ############
        
        aggregation_scales = [1, 2, 3, 4]  # Corresponding scales (3hourly, daily, weekly, monthly)
        '''
        print('just before compute msof observed_data')
        print(observed_data_for_msof)
        print('---')
        '''
        msof_value = compute_msof(observed_data_for_msof, simulated_data_for_msof, aggregation_scales,p,peak_start_date,peak_end_date,drought_start_date,drought_end_date)
        pbias_value = calculate_pbias(observed_data_for_msof, simulated_data_for_msof)
        

        r2_for_all_peaks = r2_score( observed_data_, simulated_data_)
        
        r2_for_peak = r2_score(observed_timeseries_for_peak, simulated_timeseries_for_peak)
        r2_for_drought = r2_score(observed_timeseries_for_drought, simulated_timeseries_for_drought)
        #r2_for_all_periods = r2_score(observed_data,simulated_data)
        print('ParamCombo_No','loc','r2_for_all_peaks','r2_for_drought', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency')
        print(p,location, -1*r2_for_all_peaks,-1*r2_for_drought,abs(difference_in_peak),abs(difference_in_drought),msof_value,abs(pbias_value),-1*Kling_Gupta_efficiency)
        
        metrics.append([p,location,-1*r2_for_all_peaks,-1*r2_for_drought,abs(difference_in_peak),abs(difference_in_drought),msof_value,abs(pbias_value),-1*Kling_Gupta_efficiency])
        nudge_direction.append([p,location,difference_in_peak, difference_in_drought])

    nudge_direction_df = pd.DataFrame(nudge_direction, columns = ['ParamCombo_No','loc', 'difference_in_peak','difference_in_drought'])
    print('nudge_direction_df as created on iteration ', p)
    print(p,location)
    print(nudge_direction_df)
    
    
    metrics_df = pd.DataFrame(metrics, columns = ['ParamCombo_No','loc','r2_for_all_peaks','r2_for_drought', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency'])     
    
    return metrics_df,nudge_direction_df,time_series_dict    
'''                  
     
        print('observed_data_all_peaks')
        print(observed_data_all_peaks)
        print('simulated_data_all_peaks')
        print(simulated_data_all_peaks)   
        print(observed_data_all_peaks.shape, ' * ', simulated_data_all_peaks.shape )  
      
      
        r2_for_all_peaks = r2_score(observed_data_all_peaks, simulated_data_all_peaks)
        
        r2_for_peak = r2_score(observed_timeseries_for_peak, simulated_timeseries_for_peak)
        r2_for_drought = r2_score(observed_timeseries_for_drought, simulated_timeseries_for_drought)
        r2_for_all_periods = r2_score(observed_data,simulated_data)
        
        metrics.append([p,location,-1*r2_for_all_peaks,-1*r2_for_peak,-1*r2_for_drought,-1*r2_for_all_periods,abs(difference_in_peak),abs(difference_in_drought),msof_value,abs(pbias_value),-1*Kling_Gupta_efficiency])
        nudge_direction.append([p,location,difference_in_peak, difference_in_drought])

    nudge_direction_df = pd.DataFrame(nudge_direction, columns = ['ParamCombo_No','loc', 'difference_in_peak','difference_in_drought'])
    print('nudge_direction_df as created on iteration ', p)
    print(p,location)
    print(nudge_direction_df)
    
    
    metrics_df = pd.DataFrame(metrics, columns = ['ParamCombo_No','loc','r2_for_all_peaks','r2_for_peak','r2_for_drought','r2_for_all_periods', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency'])
    

    return metrics_df,nudge_direction_df,time_series_dict

'''    


 
# Define the function
def count_xml_files(folder):
    # Create a Path object from the folder name
    folder_path = Path(folder)
    # Use rglob() to find all the xml files in the folder and its subdirectories
    xml_files = folder_path.rglob('*.xml')
    # Use len() to count the number of files
    xml_count = len(list(xml_files))
    # Return the count
    return xml_count


#directory,count_xml_files(directory + 'updatedParamFiles__1')


# In[265]:


def read_observed_flows(directory,file_,Nodes_to_be_calibrated,min_date,max_date):
    observed_flows = pd.read_csv(directory + file_)

    '''
    print('observed_flows first read')
    print(observed_flows)

    df_observed = observed_flows.pivot(index = 'time',columns = 'location', values = 'value').reset_index(level = 0).dropna()
    df_observed['time'] = pd.to_datetime(df_observed['time'])
    '''
    df_observed = observed_flows.copy()
    df_observed['time'] = pd.to_datetime(df_observed['time']).dropna()
    df_observed.set_index('time',inplace = True)
    #df_observed = df_observed.resample('D').mean()
    df_observed = df_observed.loc[min_date:max_date]
    if is_debug_mode:
        print('observed_flow' )
        print(df_observed.head(2))
        print(df_observed.tail(2))
    '''
    print('observed_flows first read')
    print(df_observed)
    '''        
    return df_observed




def modify_search_space(min_factor,max_factor,ParamsToChange,Params_applied,calibration_link,performance_metrics,iteration,reconsider_Param_Space_at_iteration, all_diff):
    print('  ***  in modify_search_space  ***')
    all_Params_applied = pd.DataFrame()
    diff = pd.DataFrame()
    
    '''print('ParamsToChange_all')
    print(ParamsToChange_all)
    print('---')
    print('calibration_link')
    print(calibration_link)'''
    #print(Params_applied)
    print(iteration,Params_applied['iteration'].unique())
    if (iteration % reconsider_Param_Space_at_iteration) == 0:
        print("      about to modify the search space " )
        for s in performance_metrics['loc'].unique():
            
            performance_metrics_s = performance_metrics[performance_metrics['loc'] == s]
            #sorted_perf = performance_metrics_s.sort_values('r2')
            best_par_combo = performance_metrics_s.sort_values('r2')['ParamCombo_No'].values[0]
            print('iteration',iteration)
            print('loc',s)
            print('best iteration (Parameter combination) so far', best_par_combo)
            
            #print(calibration_link[s])
            mask = ParamsToChange['loc'].isin(calibration_link[s])
            #print(ParamsToChange.loc[mask, 'Original_value'].shape)
            #mask_2 = (Params_applied['loc'].isin(calibration_link[s])) and  (Params_applied['iteration'] == best_par_combo)
            mask_2 = (Params_applied['loc'].isin(calibration_link[s])) & (Params_applied['iteration'] == best_par_combo)
            #print(mask_2)
            #print(Params_applied[Params_applied['iteration'] == best_par_combo]['value'].shape)
            #ParamsToChange.loc[mask, 'Original_value'] = Params_applied.loc[mask_2,'value']
            print('---****-----')
            '''print(ParamsToChange.loc[mask, 'Original_value'].shape)
            print(Params_applied.loc[mask_2,'value'].shape)
            '''
            ParamsToChange['min_Value'] = ((ParamsToChange.loc[mask,'Original_value'] + Params_applied.loc[mask_2,'value'])/2)*min_factor
            ParamsToChange['max_Value'] = ((ParamsToChange.loc[mask,'Original_value'] + Params_applied.loc[mask_2,'value'])/2)*max_factor   
            all_Params_applied = pd.concat([all_Params_applied,Params_applied])
            diff['site'] = ParamsToChange.loc[mask,'site']
            diff['parameter'] = ParamsToChange.loc[mask,'param_Name']
            diff['diff'] = ParamsToChange.loc[mask,'Original_value']-Params_applied.loc[mask_2,'value']
            diff['iteration'] = iteration
            #print(diff)
            all_diff = pd.concat([all_diff,diff], ignore_index=True)
    else:
        for s in performance_metrics['loc'].unique():
            
            performance_metrics_s = performance_metrics[performance_metrics['loc'] == s]
            #sorted_perf = performance_metrics_s.sort_values('r2')
            best_par_combo = performance_metrics_s.sort_values('r2')['ParamCombo_No'].values[0]
            print('iteration',iteration)
            print('loc',s)
            print('best iteration (Parameter combination) so far', best_par_combo)
            
            #print(calibration_link[s])
            mask = ParamsToChange['loc'].isin(calibration_link[s])
            #print(ParamsToChange.loc[mask, 'Original_value'].shape)
            #mask_2 = (Params_applied['loc'].isin(calibration_link[s])) and  (Params_applied['iteration'] == best_par_combo)
            mask_2 = (Params_applied['loc'].isin(calibration_link[s])) & (Params_applied['iteration'] == best_par_combo)
            #print(mask_2)
            #print(Params_applied[Params_applied['iteration'] == best_par_combo]['value'].shape)
            #ParamsToChange.loc[mask, 'Original_value'] = Params_applied.loc[mask_2,'value']
            print('---****-----')
            '''
            print(ParamsToChange.loc[mask, 'Original_value'].shape)
            print(Params_applied.loc[mask_2,'value'].shape)
            '''
            '''ParamsToChange['min_Value'] = ((ParamsToChange.loc[mask,'Original_value'] + Params_applied.loc[mask_2,'value'])/2)*min_factor
            ParamsToChange['max_Value'] = ((ParamsToChange.loc[mask,'Original_value'] + Params_applied.loc[mask_2,'value'])/2)*max_factor   
            '''
            all_Params_applied = pd.concat([all_Params_applied,Params_applied])
            diff['site'] = ParamsToChange.loc[mask,'site']
            diff['parameter'] = ParamsToChange.loc[mask,'param_Name']
            diff['diff'] = ParamsToChange.loc[mask,'Original_value']-Params_applied.loc[mask_2,'value']
            diff['iteration'] = iteration
            #print(diff)
            all_diff = pd.concat([all_diff,diff], ignore_index=True)
            '''print('ParamsToChange')
            print(ParamsToChange)'''
    '''
    print('-------')
    print('  all_diff')
    print('  ', all_diff)
    '''
 
    if is_debug_mode:
        print('  ***   done with modify_search_space  ***')
    return ParamsToChange,all_diff


# In[268]:
def check_string_in_log_file(file_path, target_string,last_log_message_date_time):
    if is_debug_mode:
        print('  ******  in check_string_in_log_file  ******')
    
    start_time = time.time()
    Wait_for_it = True

    while Wait_for_it:
        matching_line = run_grep_and_get_output_after_datetime(file_path, target_string, last_log_message_date_time)
        if matching_line:

            elapsed_time = time.time() - start_time
            if is_debug_mode:
                print(f"Matching line after {current_datetime}: {matching_line}")
                print('   The current single iteration took:  ', round(elapsed_time/60, 2), ' Minutes')
            # wait for the files to be completly written
            time.sleep(5)
            Wait_for_it = False
        else:
            # print(f"No matching line found after {current_datetime}.")
            time.sleep(5)
            elapsed_time = time.time() - start_time
            if is_debug_mode:
                print('      Time taken so far :,  ', round(elapsed_time/60, 2), ' Minutes')
    else:
        print("Unable to retrieve current datetime.")
        
    print('  ******  done with check_string_in_log_file  ******')   
    

# In[269]:
def count_and_delete_xml_files(folder_path):
    """
    Counts the number of XML files in the specified folder.
    Deletes all XML files and returns the total number of deleted files.
    """
    xml_file_count = 0
    deleted_file_count = 0

    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)
        if filename.lower().endswith(".xml"):
            xml_file_count += 1
            try:
                os.remove(filepath)  # Delete the XML file
                deleted_file_count += 1
            except OSError:
                print(f"Error deleting {filename}")

    return deleted_file_count

  
def check_file_count(directory_path, target_count,export_start_time):
    """
    Checks the number of files in the specified directory at regular intervals.
    Returns True if the file count reaches the given target value.
    """
    got_it = False
    repeat =  False
    previous_file_count = 0
    file_count_iteration = 0
    
    while not got_it:
        # Get the list of files in the directory
        file_list = os.listdir(directory_path)
        num_files = len(file_list)
        print('     ', num_files)

        # Compare the current file count with the target count
        if num_files < target_count:
            got_it =  False
            file_count_iteration += 1
            
            # got_it, repeat  = check_file_count(directory_path, target_count,export_start_time)
            
            #print('    ', ' no of files exported so far is')
            # Wait for a specified interval (e.g., 20 seconds)
            # 4 for 156 # 20 for 1566
            #time.sleep(20)
            time.sleep(60) # for 10 years 3 sites
                        
            # the following if clause is equivalent to waiting for 200 seconds
            # and if the file size is not increasing skipping to the next line
            if (file_count_iteration > target_count) or ((time.time() - export_start_time) > export_wait_time):
              got_it = True
              repeat = True
            

        else:
            got_it = True
            file_count_iteration = 0

        
    return got_it,repeat
    
def update_line(text):
    sys.stdout.write("\r" + " " * len(text))  # Clear the previous line
    sys.stdout.write("\r" + text)
    sys.stdout.flush()

def check_file_count_and_concatenate(directory_path, pattern, target_count):
    """
    Checks the number of files in the specified directory at regular intervals.
    Returns True if the file count reaches the given target value.
    """
    export_start_time = time.time()
    got_it = False
    repeat =  False
    previous_file_count = 0
    file_count_iteration = 0
    count_read_files = 0
    num_files = 0
    all_simulated_timeseries = pd.DataFrame()
    
    while not got_it:
        # Get the list of files in the directory
        file_list = os.listdir(directory_path)
         
    
        files = [f.replace('\\','/') for f in file_list]
    
        if len(files) > 0:
        
            for file_ in files:
                #print(file_.split('.'))
                if (not 'new' in file_.split('.')) and (not 'tmp' in file_.split('.')[0]):
                 
                    # Use the file variable directly as the address
                    with open(directory_path + file_, 'r') as xml_file_path:
        
            
                        # Parse the XML file into a dictionary
                        xml_dict = xmltodict.parse(xml_file_path.read())
            
                        mylist = []
                        
                        #ensembleMemberIndex = xml_dict['TimeSeries']['series']['header']['ensembleMemberIndex']
                        for j in xml_dict['TimeSeries']['series']['event']:
                            #print(j['@date'],j['@time'],j['@value'])
            
                            mylist.append([j['@date']+' '+j['@time'],j['@value'],xml_dict['TimeSeries']['series']['header']['locationId']])
                        mylist_df = pd.DataFrame(mylist, columns = ['time','value','location'])
            
                    #time.sleep(0.0002)
                    os.remove(directory_path + file_)            
                    all_simulated_timeseries = pd.concat([all_simulated_timeseries,mylist_df])
                    num_files += 1
                    last_read_time = time.time()
                    #print('Read and deleted file no. ', num_files)   
                

                    #update_line(f"Read and deleted file no.  {num_files}, out of {target_count}")
                    #print()                 
                else:
                    pass
                    #print('-------------------------------',file_,' spared for now')   
                    '''for i in range(1):
                        print()  '''          

                      
          
                

                
                
    
        all_simulated_timeseries['time'] = pd.to_datetime(all_simulated_timeseries['time'])
        all_simulated_timeseries['date'] = all_simulated_timeseries['time'].dt.date
        all_simulated_timeseries['value'] = all_simulated_timeseries['value'].astype(float)
        #all_simulated_timeseries.reset_index(inplace = True)
        #all_simulated_timeseries['time'] = pd.to_datetime(all_simulated_timeseries['time'])
    
        all_simulated_timeseries = all_simulated_timeseries[(all_simulated_timeseries['time'] >= min_date) & (all_simulated_timeseries['time'] <= max_date)]
        #all_simulated_timeseries.set_index('time', inplace = True)
        
    
        all_simulated_timeseries.drop_duplicates(subset = ['time','location'], keep = 'first',inplace = True)
        #all_simulated_timeseries.set_index('time', inplace = True)
      
     
        streamflow_at_all_locations = all_simulated_timeseries.pivot(index = 'time', columns = 'location',values = 'value').reset_index(level = 0)
        streamflow_at_all_locations['time'] = pd.to_datetime(streamflow_at_all_locations['time'])
        streamflow_at_all_locations.set_index('time', inplace = True)
        '''
        print('streamflow_at_all_locations')
        print(streamflow_at_all_locations)  
        '''      



        # Compare the current file count with the target count
        if num_files == target_count or (time.time() - last_read_time) > 10:
            print('target file count reached')

            got_it = True
            
    export_end_time = time.time()
    print('Time taken in export and reading file :', (export_end_time - export_start_time)/60.0 , ' Minutes')
                
    if num_files < target_count - 5:
        repeat = True
   
                     
    return got_it,repeat, streamflow_at_all_locations

def populate_xml_with_variables(param_range,Nodes_to_be_calibrated,calibration_link,addresses_dict, p,is_debug_mode,mode,df_pareto_dict,df_all_params,nudge_direction,nudge_direction_all):  
    #print('in populate_xml_with_variables') 
   
    #last_param = df_all_params.drop_duplicates(subset =['iteration','loc','parameter']).pivot(index = 'iteration', columns = 'loc', values = 'value').iloc[-1,:]
    #prev_param =  df_all_params.drop_duplicates(subset =['iteration','loc','parameter']).pivot(index = 'iteration', columns = 'loc', values = 'value').iloc[-2,:]


    
        
    print('nudge_direction_all')
    print(nudge_direction_all.sort_values(by = 'loc'))
    
    difference_in_peak,difference_in_drought = 0,0
    difference_in_peak_previous,difference_in_drought_previous = 0,0
    #if is_debug_mode:
    #print(' in populate xml with variables')   

    #print('Node to calibrate','   Observed data station' ,'  SAC SMA file to change')
    applied_par_list = []
    for n in Nodes_to_be_calibrated:

              
        for m in calibration_link[n]:
            # there might be catchments for whom no SAC - SMA is needed. 
            if m in addresses_dict.keys():
               
                if mode == 'contineous_range_search':
                    if len(nudge_direction_all) > 1*len(calibration_link.keys()):
                        #print('-----------------11-----------------')
                        difference_in_peak,difference_in_drought = nudge_direction[(nudge_direction['loc'] == n) ][['difference_in_peak','difference_in_drought']].astype(float).values[-1].tolist()
                        difference_in_peak_previous,difference_in_drought_previous = nudge_direction_all[(nudge_direction_all['loc'] == n) ][['difference_in_peak','difference_in_drought']].astype(float).values[-2].tolist()  

                            
                     
                        last_param_df = df_all_params[(df_all_params['iteration'] == (p-1)) & (df_all_params['loc'] == n)].pivot(index = 'iteration', columns = 'parameter', values = 'value')
                        prev_param_df =  df_all_params[(df_all_params['iteration'] == 0) & (df_all_params['loc'] == n)].pivot(index = 'iteration', columns = 'parameter', values = 'value')
                        '''
                        print('last_param_df',last_param_df)
                        print()
                        print('prev_param_df',prev_param_df)
                        '''
                        
                        prev_param = {}
                        for j in prev_param_df.columns:
                            prev_param[j] = prev_param_df.loc[:,j].values[0]
                            
                        last_param = {}
                        for j in last_param_df.columns:
                            last_param[j] = last_param_df.loc[:,j].values[0]
                                                        
                        '''
                        print()
                        print('last_param (iloc - 1)')
                        print(last_param)
                        print()
                        print('prev_param (iloc - 2)')
                        print(prev_param) 
                        '''
 
                                                
                    else:
                        #print('--------------------12 ---------')
                        difference_in_peak,difference_in_drought =  0.0,0.0
                                       
               
                    # TO Do check the following carefully
                    # put the following outside the function and after the calculation of the performance metrics
                    if difference_in_peak > 0 :
                        #print(' ----- --- 1')
                        # increase runoof only
                        actions_to_take['increase_only_runoff']['act'] = True      
                      
                             
                    elif difference_in_peak < 0 :
                        #print(' ----- --- 2')              
                        # decrease runoff and decrease baseflow
                        actions_to_take['decrease_only_runoff']['act'] = True
               
         
                    else:  
                        #print('--3 --- difference_in_peak,m, p ', m,n, difference_in_peak)
                     
                        # for grid searches make all parameter available for changing
                        for ac in actions_to_take.keys():
                            actions_to_take[ac]['act'] = False
            
                        actions_to_take['take_no_action']['act'] = True         
                   
                                        
                    for i,j in actions_to_take.items():
        
                        if j['act'] == True:
                            action_increaseParams = [p for p in j['increase_params']]  
     
                    print(n, action_increaseParams)      
                        

                             
                line = addresses_dict[m]
                line
                if is_debug_mode:
                    print(n,'        ', m,'         ',line)

                file_name, file_dir, node_name, node_directory = os.path.basename(line.strip()),'/'.join(line.strip().split('/')[:-1]), os.path.dirname(line.strip()).split('/')[-1],'/'.join(line.strip().split('/')[:-2])
   
                        
                file_out = file_name.replace('template_','')
                file_in = file_name.replace('template_','')

           
                with open(line) as xml_file_path:
                    # Parse the XML file into a dictionary
                    xml_dict = xmltodict.parse(xml_file_path.read())


                newXml = xml_dict.copy()
                newXml_update = xml_dict['parameters']['group'].copy()
                param_dict = {}
                
                if mode == 'genetic_algorithm_search':
                    if  (m in df_pareto_dict.keys()):
                        df_pareto_list = df_pareto_dict[m]

                          
                    typetoconduct = np.random.random()
                  
                    if is_debug_mode:
                        print('typetoconduct  ', typetoconduct)
                        print(param_dict) 
                        print('before changing' , param_dict)
                    
                    doing_crossover,doing_mutation,doing_averaging,doing_randomize = False,False,False,False
        
                    if (p > 5) and (typetoconduct <= 0.2) and (len(df_pareto_list) > 1):
                        doing_averaging = True
                    elif (p > 5) and (typetoconduct >= 0.9) and (len(df_pareto_list) > 1):
                        doing_crossover = True
                    elif (p > 5) and ((typetoconduct <= 0.3) and (typetoconduct > 0.2)) :
                        doing_mutation = True
                    else:
                        doing_randomize = True
                    
                          
                    if is_debug_mode:
                        print('doing_crossover,doing_mutation,doing_averaging',doing_crossover,doing_mutation,doing_averaging)                                                        
                    if any([doing_crossover,doing_mutation,doing_averaging]):
    
                        df_all_params_  = df_all_params[(df_all_params['iteration'].isin(df_pareto_list[:2])) & (df_all_params['loc'] == m)]
                        all_par_dict = {}
                        for pp in df_pareto_list[:2]:
                            #print(pp)
                            df_all_params_1 = df_all_params_[df_all_params_['iteration']==pp]
                            par_dict = {}
                            for i,j in df_all_params_1.iterrows():
                                par_dict[j['parameter']] = float(j['value'])
                            all_par_dict[pp] = par_dict
                          
    
                       
                        df = pd.DataFrame(all_par_dict)
                        df['mean'] = round(df.mean(axis=1),4)
            
                      
                        
                        if len(df) > len(df.dropna()):
                            doing_crossover,doing_mutation,doing_averaging = False,False,False
    
                            try:
                                subprocess.run(['cp', file_dir + '/'+ os.path.basename(line.strip())[:-4] + '_original.xml', file_dir + '/'+ os.path.basename(line.strip())], capture_output=False, text=True)
                            except subprocess.CalledProcessError as e:
                                print(f"Error executing 'cp': {e}")
                                return None
    
                                                                
                    if doing_averaging :
                      
                        for k in range(1):
                            print()
                        print('doing averaging')
                        for k in range(1):
                            print()
                        param_dict = df['mean'].to_dict()   
                                      
                    if doing_mutation :
                        #changer_tag = {param_range[i]:int(np.random.random()) t for t in param_range.keys()}
                        for k in range(1):
                            print()                    
                        print('do mutation of the best ')                                    
    
                        param_df = df_all_params[(df_all_params['loc'] == m) & (df_all_params['iteration'] == df_pareto_list[0])] #df[df_pareto_list[0]].to_dict()
                        param_dict = {}
                        for i,j in param_df.iterrows():
                            param_dict[j['parameter']] = j['value']
                        #print(param_dict)
                        
                        for k in range(1):
                            print()  
                                              
                    if doing_crossover :
              
                        for k in range(1):
                            print()
                        print('doing cross over')
                        for k in range(2):
                            print()                    
                        try:
                            row = np.random.randint(1,df.shape[0]-1)
                            #print(row)
                        except:                  
                            row = int(df.shape[0]/2)
                            #print('in except', row)
                                               
                        mydict1,mydict2 = df.iloc[:row,:][df_pareto_list[0]].to_dict(),df.iloc[row:,:][df_pareto_list[1]].to_dict()
                        '''
                        print('mydict1',mydict1)
                        print('mydict2',mydict2)
                        '''
                 
                        for i,j in mydict2.items():
                            mydict1[i] = j
                        param_dict = mydict1
                            
                     
                        if doing_randomize:
                            for k in range(1):
                                print()
                            print('doing randomize')
                            for k in range(1):
                                print()                      
                    
                #print('after changing' , param_dict)
                    
                for i,j in xml_dict['parameters']['group'].items():
                    myupdated_list = []
                    myParamsToupdated_list = []
                    if i == 'parameter':
                        '''
                        '''
                       
                        for k in j:
                            if 'dblValue' in k.keys():
                                #print(param_range[k['@id']][0],param_range[k['@id']][1])
 
                                
                                if mode == 'grid_search': 
                                    if k['@id'] in action_increaseParams:
                                        if param_range[k['@id']][2] == True:
                                            
                                            val = round(param_range[k['@id']][0] + (p/Grid_Interval)*(param_range[k['@id']][1]- param_range[k['@id']][0]),3)
                                            if val > param_range[k['@id']][1]:
                                                val = 0.8*param_range[k['@id']][1]
                                            if val < param_range[k['@id']][0]:
                                                val = 1.01*param_range[k['@id']][0]
                                                                                            
                                            if is_debug_mode:
                                                print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                        else:
                                            if is_debug_mode:
                                                print('Not changing ' , k['@id'] , ' ' ,k['dblValue'])
                                            val = float(k['dblValue'])
                                            k['dblValue'] = val
                                    else:
                                        if param_range[k['@id']][2] == True:
                                            val= param_range[k['@id']][0]
                                            k['dblValue'] = round(val,3)
                                        else:
                                            if is_debug_mode:
                                                print('Not changing ' , k['@id'] , ' ' ,k['dblValue'])
                                            val = float(k['dblValue'])
                                            k['dblValue'] = val                                            

                                    k['dblValue'] = val                                           
                                elif mode == 'randomized_grid_search':
 
                                    if param_range[k['@id']][2] == True:
                                        weight = np.random.random()
                                        val = round(param_range[k['@id']][0] + (round(weight*Grid_Interval,1)/Grid_Interval)*(param_range[k['@id']][1]- param_range[k['@id']][0]),3)
                                        
                                        if val > param_range[k['@id']][1]:
                                            val = 0.8*param_range[k['@id']][1]
                                        if val < param_range[k['@id']][0]:
                                            val = 1.01*param_range[k['@id']][0]
                                                                                            
                                        if is_debug_mode:
                                            print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                    else:
                                        if is_debug_mode:
                                            print('Not changing ' , k['@id'] , ' ' ,k['dblValue'])
                                        val = float(k['dblValue'])
                                        k['dblValue'] = val
           
                                                                                                
                                elif mode == 'contineous_range_search':
                                       
                                    #print(' ----- --- 5')                                
                                    if k['@id'] in action_increaseParams and param_range[k['@id']][2] == True:
                                        '''
                                        print('n,difference_in_peak, difference_in_drought', n,difference_in_peak,difference_in_drought)
                                        print('n,difference_in_peak_previous, difference_in_drought', n,difference_in_peak_previous,difference_in_drought_previous)                           
                                        '''
                                        weight = 0.1*np.random.random()
                                        
                                        if len(nudge_direction) > 3 and difference_in_peak*difference_in_peak_previous < 0 : # if they have different signs
                                           val = round((last_param[k['@id']] + prev_param[k['@id']])/2,3)
                                           #print('----- 6 -----, node, val' , m, k['@id'], val)
                                           
                                        elif difference_in_peak_previous > 0 and difference_in_peak > 0:
                                            val = round(float(prev_param[k['@id']]) + (0.1-weight)*float(prev_param[k['@id']]),3)
                                            #print('-------9-----------', m,k['@id'], val)
                                           
                                           
                                        elif difference_in_peak > 0:
                                            val = round(float(last_param[k['@id']]) + weight*(param_range[k['@id']][1]- float(k['dblValue'])),3)
                                            #print('----- 77 ----- val' ,m, k['@id'], val)
                                            #print(n, action_increaseParams) 
                                                    
                                        elif difference_in_peak < 0:
                                            val = round(float(prev_param[k['@id']]) + weight*(param_range[k['@id']][1]- float(k['dblValue'])),3)
                                            #print('----- 88 ----- val' ,m, k['@id'], val)
                                            #print(n, action_increaseParams)                                         
                                        else:
                                            val = round(float(k['dblValue']) + (0.1-weight)*(param_range[k['@id']][1] - float(k['dblValue'])),3)
                                            #print('----- 7 ----- val' ,m, k['@id'], val)
                                        
      
                                    else:
                                       if is_debug_mode:
                                           print('Not changing ' , k['@id'] , ' ' ,k['dblValue'])
                                       val = float(k['dblValue'])
                                       k['dblValue'] = val                                              
                         
                       
                                    k['dblValue'] = val                                              
                                elif mode == 'genetic_algorithm_search':
                                                                                               
                                    if param_range[k['@id']][2] == True:
                                                                                                                    
                                        if doing_crossover :
                                            # do cross_over                                                                  
                                            val = round(float(param_dict[k['@id']]),3)
                                            

                                            if is_debug_mode:
                                                print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                                                                                                                                  
                                        elif doing_mutation:
                                            # do mutaton
                                            if int(np.random.random()) > 0.8:
    
                                                weight = np.random.random()
                                             
                                                val = round(float(param_dict[k['@id']]) + ((0.5 - weight)/50)*(param_range[k['@id']][1]- param_range[k['@id']][0]),3)
                                                
                                                if val > param_range[k['@id']][1]:
                                                    val = param_range[k['@id']][1]
                                                if val < param_range[k['@id']][0]:
                                                    val = param_range[k['@id']][0]
                                                        
                                                if is_debug_mode:
                                                    print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                            
                                        elif doing_averaging :
                                            # do averaging
                     
                                                                      
                                            val = round(float(param_dict[k['@id']]),3) 
                                            
         
                                            if is_debug_mode:
                                                print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                                                                            
                                        elif doing_randomize:
                                            # randomize
                                      
                  
                                            weight = np.random.random()
                                         
                                            val = round(weight*(param_range[k['@id']][1]- param_range[k['@id']][0]),3)
                                            #print(k['dblValue'], val,param_range[k['@id']][0],param_range[k['@id']][1])
                                            if val > param_range[k['@id']][1]:
                                                val = param_range[k['@id']][1]
                                            if val < param_range[k['@id']][0]:
                                                val = param_range[k['@id']][0]
                                                
                                            if is_debug_mode:
                                                print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                                


                                        else : 
               
                                            print('Something clearly gone wrong') 
                                            val = float(k['dblValue'])
                                            k['dblValue'] = val            
                                            print('set the previous parameter value for ',k['@id'] , ' for ', m)                                                                         
                                      
                                    
                                    else:
                                        val = float(k['dblValue'])
                                        k['dblValue'] = val                                                                                  
     
                                    k['dblValue'] = val                                       
                                applied_par_list.append([line.split('_')[-3],k['@id'],k['dblValue'],p])
 

                                myupdated_list.append({'@id':k['@id'],'description': None, 'dblValue':float(val)})

                            else:
                                myupdated_list.append(k) 
                                  
                if is_debug_mode:
          
                    print(' in iteration :', p)
                    for jj in myupdated_list:
                        print(jj)
               
                       
                newXml_update[i] = myupdated_list
                xml_dict['parameters']['group']['parameter'] = newXml_update['parameter'].copy()
          
          
                # Convert the dictionary to an XML string
                xml_str = xmltodict.unparse(xml_dict, pretty=True)
          
                # Write the XML string to a file
                # with open(out_xml_file_path, 'w') as f:
                with open(line, 'w') as f:
                    f.write(xml_str)
                    
                directory_for_copy = '/mnt/home/rgeressu/UTA_Automated_Calibration/Calibration_output/' + n.lower() + '/'
                #print('directory_for_copy', directory_for_copy)
                with open(directory_for_copy + file_name + '_' + str(p) , 'w') as f:
                    f.write(xml_str)                     
                '''
                if is_debug_mode:
                    with open(line + '_' + str(p) + '.xml', 'w') as f:
                        f.write(xml_str)                               
                '''
                applied_par_list_df = pd.DataFrame(applied_par_list, columns = ['loc','parameter','value','iteration'])
                
    return applied_par_list_df

                
def read_variables_from_SACSMA_xml_on_first_iteration(Nodes_to_be_calibrated,calibration_link,addresses_dict, p,is_debug_mode):   
    #print(' in read_variables_from_SACSMA_xml_on_first_iteration where p = ', p)  
    if is_debug_mode:
        print(' in read sac sma xml with variables')   
        print('Node to be calibrate','   Observed data station' ,'  SAC SMA file to change')
        
    applied_par_list = []
    for n in Nodes_to_be_calibrated:
        for m in calibration_link[n]:
            # there might be catchments for whom no SAC - SMA is needed. 
            if m in addresses_dict.keys():

          

                                
                line = addresses_dict[m]
                if is_debug_mode:
                    print(n,'        ', m,'         ',line)

                file_name, file_dir, node_name, node_directory = os.path.basename(line.strip()),'/'.join(line.strip().split('/')[:-1]), os.path.dirname(line.strip()).split('/')[-1],'/'.join(line.strip().split('/')[:-2])

                
                file_out = file_name.replace('template_','')
                file_in = file_name.replace('template_','')

                try:
                    subprocess.run(['cp', file_dir + '/'+ os.path.basename(line.strip())[:-4] + '_original.xml', file_dir + '/'+ os.path.basename(line.strip())], capture_output=False, text=True)
                    print('copied originals')
                except subprocess.CalledProcessError as e:
                    print(f"Error executing 'cp': {e}")
                    return None     
                          
                with open(line) as xml_file_path:
                    # Parse the XML file into a dictionary
                    xml_dict = xmltodict.parse(xml_file_path.read())


                newXml = xml_dict.copy()
                newXml_update = xml_dict['parameters']['group'].copy()
                
                
                for i,j in xml_dict['parameters']['group'].items():
                    myupdated_list = []
                    myParamsToupdated_list = []
                    if i == 'parameter':
                        '''
                        '''
                        for k in j:
                            if 'dblValue' in k.keys():
                                applied_par_list.append([line.split('_')[-3],k['@id'],k['dblValue'],p])
 
                             

                                myupdated_list.append({'@id':k['@id'],'description': None, 'dblValue':k['dblValue']})

                            else:
                                myupdated_list.append(k) 
                                  
                if is_debug_mode:
                    pass
                    '''
                    print(' in iteration :', p)
                    for jj in myupdated_list:
                        print(jj)
                    '''                       
                newXml_update[i] = myupdated_list
                xml_dict['parameters']['group']['parameter'] = newXml_update['parameter'].copy()
          
          
                # Convert the dictionary to an XML string
                xml_str = xmltodict.unparse(xml_dict, pretty=True)
          
     
                '''
                if is_debug_mode:
                    with open(line + '_' + str(-1) + '.xml', 'w') as f:
                      f.write(xml_str)        
                '''                       
                directory_for_copy = '/mnt/home/rgeressu/UTA_Automated_Calibration/Calibration_output/' + n.lower() + '/'
                #print('directory_for_copy',directory_for_copy)
                with open(directory_for_copy + file_name + '_' + str(p) , 'w') as f:
                    f.write(xml_str) 
                                  
                applied_par_list_df = pd.DataFrame(applied_par_list, columns = ['loc','parameter','value','iteration'])
                
    return applied_par_list_df  
    
     
def weight_SAC_SMA_params_from_top_performing_alternatives(params_dict,param_range,Nodes_to_be_calibrated,calibration_link,addresses_dict, p,is_debug_mode,mode): 
    print(' ---     weight_SAC_SMA_params_from_top_performing_alternatives  ----  ')
    if is_debug_mode:
        print(' in populate xml with variables')   
        print('Node to be calibrate','   Observed data station' ,'  SAC SMA file to change')
        
    applied_par_list = []
    for n in Nodes_to_be_calibrated:
        for m in calibration_link[n]:
            # there might be catchments for whom no SAC - SMA is needed. 
            if m in addresses_dict.keys():

          

                                
                line = addresses_dict[m]
                if is_debug_mode:
                    print(n,'        ', m,'         ',line)

                file_name, file_dir, node_name, node_directory = os.path.basename(line.strip()),'/'.join(line.strip().split('/')[:-1]), os.path.dirname(line.strip()).split('/')[-1],'/'.join(line.strip().split('/')[:-2])

                
                file_out = file_name.replace('template_','')
                file_in = file_name.replace('template_','')

           
                with open(line) as xml_file_path:
                    # Parse the XML file into a dictionary
                    xml_dict = xmltodict.parse(xml_file_path.read())


                newXml = xml_dict.copy()
                newXml_update = xml_dict['parameters']['group'].copy()
                
                
                for i,j in xml_dict['parameters']['group'].items():
                    myupdated_list = []
                    myParamsToupdated_list = []
                    if i == 'parameter':
                        '''
                        '''
                        for k in j:
                            if 'dblValue' in k.keys():
        
                                if param_range[k['@id']][2] == True:
                                    
                                    val = round(params_dict[k['@id']],3)
                                   
                                    if is_debug_mode:
                                        print('Changing ', k['@id'],  'from ', k['dblValue'], ' to ', val, ' on iteration ', p)
                                else:
                                    if is_debug_mode:
                                        print('Not changing ' , k['@id'] , ' ' ,k['dblValue'])
                                    val = k['dblValue']
                                    k['dblValue'] = val
      

                                    
                                applied_par_list.append([line.split('_')[-3],k['@id'],k['dblValue'],p])
 

                                myupdated_list.append({'@id':k['@id'],'description': None, 'dblValue':float(val)})

                            else:
                                myupdated_list.append(k) 
                                                         
                newXml_update[i] = myupdated_list
                xml_dict['parameters']['group']['parameter'] = newXml_update['parameter'].copy()
          
          
                # Convert the dictionary to an XML string
                xml_str = xmltodict.unparse(xml_dict, pretty=True)
          
                # Write the XML string to a file
                # with open(out_xml_file_path, 'w') as f:
                with open(line, 'w') as f:
                    f.write(xml_str)   
     
                applied_par_list_df = pd.DataFrame(applied_par_list, columns = ['loc','parameter','value','iteration'])
                
    return applied_par_list_df



     
                    
def prepare_SAC_SMA_files_And_Run_SA(param_ranges,Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode,mode,all_ParamsToChange_applied,outputs_directory,target_file_count,df_pareto_dict, all_ParamsToChange_applied_,nudge_direction,nudge_direction_all):
    ParamsToChange_applied = populate_xml_with_variables(param_ranges,Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode,mode,df_pareto_dict,all_ParamsToChange_applied_,nudge_direction,nudge_direction_all)  
    all_ParamsToChange_applied = pd.concat([all_ParamsToChange_applied,ParamsToChange_applied],ignore_index = True)
    if is_debug_mode:
        print('all_ParamsToChange_applied')
        print(all_ParamsToChange_applied)
        
    deleted_count = count_and_delete_xml_files(outputs_directory)
    print(f"Deleted {deleted_count} output  files from previous runs before iteration : {iteration}")
    
    
    if is_debug_mode:
        print('about to start pyautogui')
    
    # Wait for the software to load
    
    #pyautogui.click(1102, 1059)
    #when using personal Dell laptop
    pyautogui.click(582, 961)
    
    # pyautogui.click(1025, 1059)
    #for the new computer
    # Select the Delft FEWS Standalone from teh toolbar to activate it
    #pyautogui.click(2364,522)
    
    pyautogui.sleep(5)
    
    
    # load the config files (Refresh)
    # this is essential because the newly written modulePar files need to be uploaded to the system 
     
    pyautogui.press('f5')
    print('The Delft FEWS integrated models in the SA will start to computer shortelly')
    pyautogui.sleep(3)
    
    
    # Run the models using the shortcut key for the 'Run' button
     # i.e., Press Alt + R
    pyautogui.hotkey('alt', 'r')
    time.sleep(0.5)
    pattern = str(f'*SQIN*.xml')
     
    got_it,repeat, df_simulated = check_file_count_and_concatenate(outputs_directory, pattern, target_file_count)
   
    if is_debug_mode:
        print('pyautogui slept for 1 seconds')

    return all_ParamsToChange_applied,got_it,repeat, df_simulated
    
def runner(Location_of_the_chps,df_observed, min_factor,max_factor,inputs_directory,outputs_directory,special_directory,log_directory,log_file,target,ParamsToChange,params_tochang_file,list_address,folderInDirectory,number_of_trials,reconsider_Param_Space_at_iteration,is_debug_mode,min_date, max_date, target_file_count,mode):
    print('******  in runner  ******')
    
    #ParamsToChange = read_ParamsToChange(special_directory,params_tochang_file)

    Nodes_to_be_calibrated,calibration_link = read_nodes_to_calibrate(special_directory)
    print('Calibrating for : ')
    for i,j in calibration_link.items():
        if i in Nodes_to_be_calibrated:
            print(i)
            
    print('Watershed models to_be calibrated')
    for n in Nodes_to_be_calibrated:
        print(n) 
    

    
    
    

    all_ParamsToChange_applied  = pd.DataFrame()
    all_performance_metrics = pd.DataFrame()
    all_simulated_time_series = pd.DataFrame()
    time_series_dict_all = {}
    
    '''
    if iteration == 0:
        print('Reading the first SACSMA file fo checking in debug mode')
        print('iteration : ', iteration)

        

    ParamsToChange_applied = read_variables_from_SACSMA_xml_on_first_iteration(Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode)
    all_ParamsToChange_applied = pd.concat([all_ParamsToChange_applied,ParamsToChange_applied],ignore_index = True)
    '''            
    #all_diff = pd.DataFrame({0:['N/A','N/A',0,0]},columns = ['site','parameter','diff','iteration'])
    iteration = 0
    df_pareto = pd.DataFrame()
    df_pareto_list = []
    df_pareto_dict = {}
    nudge_direction_all = pd.DataFrame()
    #nudge_direction = pd.DataFrame()
    nudge_direction_ = pd.DataFrame()
    
    while iteration < number_of_trials:
        print('iteration : ', iteration)
        


        if iteration == 0:
            print('Reading the first SACSMA file fo checking in debug mode')
            ParamsToChange_applied = read_variables_from_SACSMA_xml_on_first_iteration(Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode)
            print('first parameters')
            print(ParamsToChange_applied.pivot(index = 'loc', columns = 'parameter', values = 'value'))
            
            if is_debug_mode:
                print('all_ParamsToChange_applied')
                print(all_ParamsToChange_applied)
                
            deleted_count = count_and_delete_xml_files(outputs_directory)
            print(f"Deleted {deleted_count} output  files from previous runs before iteration : {iteration}")
            
            
            if is_debug_mode:
                print('about to start pyautogui')
            
            # Wait for the software to load
            
            #pyautogui.click(1102, 1059)
            #when using personal Dell laptop
            #pyautogui.click(582, 961)
            # pyautogui.click(1025, 1059)
            #for the new computer
            # Select the Delft FEWS Standalone from teh toolbar to activate it
            pyautogui.click(2364,522)
            
            pyautogui.sleep(5)
            
            
            # load the config files (Refresh)
            # this is essential because the newly written modulePar files need to be uploaded to the system 
             
            pyautogui.press('f5')
            print('The Delft FEWS integrated models in the SA will start to computer shortelly')
            pyautogui.sleep(3)
            
            
            # Run the models using the shortcut key for the 'Run' button
             # i.e., Press Alt + R
            pyautogui.hotkey('alt', 'r')
            time.sleep(1.5)
            
            if is_debug_mode:
                print('pyautoguid slept for 1 seconds')
        
            all_ParamsToChange_applied = pd.concat([all_ParamsToChange_applied,ParamsToChange_applied],ignore_index = True)
 
            pattern = str(f'*SQIN*.xml')
          
     
            got_it,repeat, df_simulated = check_file_count_and_concatenate(outputs_directory, pattern, target_file_count)
            
            performance_metrics,nudge_direction_,time_series_dict = calc_performance_metrics_in_specific_time_frame(df_observed,df_simulated,iteration,is_debug_mode,min_date,max_date)
            nudge_direction_all = pd.concat([nudge_direction_all,nudge_direction_], ignore_index = True)
            print('nudge_direction_all')
            print(nudge_direction_all.sort_values(by = 'loc'))
            time_series_dict_all[str(iteration)] = time_series_dict
            print(time_series_dict_all.keys())
            # nudge_direction # columns = ['ParamCombo_No','loc', 'difference_in_peak','difference_in_drought']
            #difference_in_peak,difference_in_drought = performance_metrics[(performance_metrics['ParamCombo_No'] == iteration)][['difference_in_peak','difference_in_drought']].astype(float).values[0].tolist()
            

                                                
            all_performance_metrics = pd.concat([all_performance_metrics,performance_metrics])            
        
            #print(' ******* 1 **************')
             

            # Initializing the action_increaseParams 
            action_increaseParams = [p for p in actions_to_take['take_no_action']['increase_params']]
            
        elif iteration > 0 :
            #print(' ******* 3 **************')
            print('nudge_direction_ before being consumed on iteration ', iteration)
            print(nudge_direction_)
            pattern = str(f'*SQIN*.xml')

            all_ParamsToChange_applied,got_it,repeat, df_simulated = prepare_SAC_SMA_files_And_Run_SA(param_ranges,Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode,mode,all_ParamsToChange_applied,outputs_directory,target_file_count,df_pareto_dict,all_ParamsToChange_applied,nudge_direction_,nudge_direction_all)          
    
            #print(' ******* 3 **************') 
            
            if repeat == True:
                print(' ******* 4 **************') 
                print('Something went wrong - trying another run')
                all_ParamsToChange_applied = all_ParamsToChange_applied.iloc[:-1]
                time.sleep(1)
                all_ParamsToChange_applied, got_it,repeat, df_simulated = prepare_SAC_SMA_files_And_Run_SA(param_ranges,Nodes_to_be_calibrated,calibration_link,addresses_dict, iteration,is_debug_mode,mode,all_ParamsToChange_applied,outputs_directory,target_file_count,df_pareto_dict,all_ParamsToChange_applied,nudge_direction_,nudge_direction_all) 
    
         
                     
                performance_metrics,nudge_direction_,time_series_dict = calc_performance_metrics_in_specific_time_frame(df_observed,df_simulated,iteration,is_debug_mode,min_date,max_date)
                nudge_direction_all = pd.concat([nudge_direction_all,nudge_direction_], ignore_index = True)
                print('nudge_direction_all')
                print(nudge_direction_all.sort_values(by = 'loc'))
                time_series_dict_all[str(iteration)] = time_series_dict
                print(time_series_dict_all.keys())
                # nudge_direction # columns = ['ParamCombo_No','loc', 'difference_in_peak','difference_in_drought']
                #difference_in_peak,difference_in_drought = performance_metrics[(performance_metrics['ParamCombo_No'] == iteration)][['difference_in_peak','difference_in_drought']].astype(float).values[0].tolist()
                
                                                         
                all_performance_metrics = pd.concat([all_performance_metrics,performance_metrics])
                                    
            else:
                      
                print(f"Target file count ({target_file_count}) reached!")
        
                #print(' ******* 2 **************')                            
                if is_debug_mode:
                    print('About to sleep for 0.5 sec')
                
                time.sleep(0.5)
                
    
            
                if is_debug_mode:
                    print()
                    print('df_observed')
                    print(df_observed)
                    
                    print('df_simulated')
                    print(df_simulated)
                    print()
                    
                    # filter out simulated data for time periods where observed data is missing
                    print('before filtering NA ')
                    print('length of observed', len(df_observed))
                    print('length of simulated', len(df_simulated))
    
    
             
              
                     
                performance_metrics,nudge_direction_,time_series_dict = calc_performance_metrics_in_specific_time_frame(df_observed,df_simulated,iteration,is_debug_mode,min_date,max_date)
                nudge_direction_all = pd.concat([nudge_direction_all,nudge_direction_], ignore_index = True)
                print('nudge_direction_all')
                print(nudge_direction_all.sort_values(by = 'loc'))
                time_series_dict_all[str(iteration)] = time_series_dict
                print(time_series_dict_all.keys())
                # nudge_direction # columns = ['ParamCombo_No','loc', 'difference_in_peak','difference_in_drought']
                #difference_in_peak,difference_in_drought = performance_metrics[(performance_metrics['ParamCombo_No'] == iteration)][['difference_in_peak','difference_in_drought']].astype(float).values[0].tolist()
                
                

                                                
                all_performance_metrics = pd.concat([all_performance_metrics,performance_metrics])
                
                if iteration > 2:
                 
                    all_performance_metrics_0 =   all_performance_metrics[['ParamCombo_No','loc','r2_for_all_peaks','r2_for_drought', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency']]          
                               
                    selected_columns = ['r2_for_all_peaks','r2_for_drought','Kling_Gupta_efficiency']  
                    
                    for c in all_performance_metrics_0.columns:
                        if c in selected_columns:
                            all_performance_metrics_0[c] = all_performance_metrics_0[c].apply(lambda x: -1*x)  
                                
                    all_performance_metrics_1 = all_performance_metrics_0  
                    print('all_performance_metrics_1.columns', all_performance_metrics_1.columns)   
                    print()                             
                    df_pareto_dict = {}
                    for focusnode in Nodes_to_be_calibrated:
                        print('For gauge', focusnode)
                        print()
   
                        all_performance_metrics_ = all_performance_metrics_1[all_performance_metrics_1['loc'] == focusnode][['r2_for_all_peaks','r2_for_drought', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency']].dropna()
                        #all_performance_metrics_ = all_performance_metrics_.dropna()
                        #all_performance_metrics_1 =   all_performance_metrics_0[all_performance_metrics_0['loc'] == focusnode][['ParamCombo_No','loc','r2_for_all_peaks','r2_for_drought', 'difference_in_peak','difference_in_drought','msof','pbias','Kling_Gupta_efficiency']].copy()                      
                        all_ParamsToChange_applied_ = all_ParamsToChange_applied[all_ParamsToChange_applied['loc'].isin(calibration_link[focusnode])].copy()
                        
            
                        of_cols = [-1*i for i in range(1,8)]
                        
                        nondominated2 = pareto.eps_sort([list(all_performance_metrics_.itertuples(False))], of_cols)
                        df_pareto = pd.DataFrame(nondominated2,columns = all_performance_metrics_.columns)
            
         
                        
                        mylist = []
                        for i,j in df_pareto.iterrows():
                            for m,n in all_performance_metrics_1.iterrows():      
                                if all(j[s] == n[s] for s in selected_columns):
                
                                    mylist.append(n['ParamCombo_No'])
                    
                        all_performance_metrics_2 = all_performance_metrics_1[(all_performance_metrics_1['ParamCombo_No'].isin(mylist)) & (all_performance_metrics_1['loc'] == focusnode)]                        
                        

                        all_performance_metrics_2.sort_values(by = ['r2_for_all_peaks','Kling_Gupta_efficiency','msof','pbias'], ascending = False, inplace = True)
                        df_pareto_list = list(all_performance_metrics_2['ParamCombo_No'].values)
                        df_pareto_dict[focusnode] = df_pareto_list
                        
                        print('df_pareto_dict just created')
                        print(df_pareto_dict)
            
                                        
                        if show_results:
                            print('Best performance so far: i.e.,',df_pareto.shape[0],' out of ', all_performance_metrics_.shape[0], ' alternatives')
                            temp_perf = all_performance_metrics_2[['loc','ParamCombo_No','r2_for_all_peaks','Kling_Gupta_efficiency','msof','pbias']]
                            temp_temp_perf = temp_perf[(temp_perf['loc'] == focusnode) & (temp_perf['ParamCombo_No'].isin(df_pareto_dict[focusnode]))]
                            print(temp_temp_perf)
                            print()                          
                            print('Non dominated solutions so far (for all objectives) but ranked for r2_for_all_peaks : ')
                            print(temp_temp_perf.sort_values(by = ['loc','r2_for_all_peaks'], ascending  = False))
                            print()
                            
                            if len(df_pareto_list) > 1:
                               
                                print('Parameter values for best r2_for_all_periods')
                                params = all_ParamsToChange_applied_[(all_ParamsToChange_applied_['loc' ] == focusnode) & (all_ParamsToChange_applied_['iteration' ].isin(df_pareto_list[:3]))][['iteration','parameter','value']] #.iloc[1:])
                                print(params[['parameter','value']].T)
                                '''
                                for ppp in params['loc'].unique():
                                    print(ppp)
                                    print(params[params['loc'] == ppp][['parameter','value']].T)
                                '''
  
        iteration += 1                 
        if (iteration) > 0 and ((iteration % output_results_at_trial_intervals_of) == 0):
            
            all_performance_metrics.to_csv('./Calibration_output/' + 'performance_metrics_'+str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration)  + '.csv')
            all_ParamsToChange_applied.to_csv('./Calibration_output/' + 'all_Params_applied_'+str(Calib_identifier)+'_' +  str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration)  + '.csv')
            
            # Write the data to a JSON file
            with open('./Calibration_output/' + 'time_series_dict_' +str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '_' + str(iteration) + '.json', 'w') as json_file:
                json.dump(time_series_dict_all, json_file, indent=4)  # The 'indent' parameter adds pretty formatting
                
            if iteration > (2*output_results_at_trial_intervals_of)  :
                try:
                  os.remove('./Calibration_output/' + 'performance_metrics_'+str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration-2*output_results_at_trial_intervals_of)  + '.csv')

                  os.remove('./Calibration_output/' + 'all_Params_applied_'+str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration-2*output_results_at_trial_intervals_of)  + '.csv')
                  
                  os.remove('./Calibration_output/' + 'time_series_dict_'+str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration-2*output_results_at_trial_intervals_of)  + '.csv')
                  print('backup result fiels removed')
                  
                except:
                    print('no files removed for now')
                                        
                #all_simulated_time_series.to_csv('./Calibration_output/' + 'all_simulated_time_series_'+str(Calib_identifier)+'_' +  str(running_mode) + '_' +str(number_of_trials) + '_' +str(iteration)  + '.csv')    
             
            #iteration += 1 
            #ParamsToChange,all_diff = modify_search_space(min_factor,max_factor,ParamsToChange,ParamsToChange_applied,calibration_link,performance_metrics,iteration,reconsider_Param_Space_at_iteration,all_diff)  
        # modify_search_space(min_factor,max_factor,ParamsToChange,all_ParamsToChange_applied,calibration_link,performance_metrics,iteration,reconsider_Param_Space_at_iteration,all_diff)  
    print('****** done with runner  ******')
    #return all_performance_metrics,all_ParamsToChange_applied,all_diff
    return all_performance_metrics,all_ParamsToChange_applied,time_series_dict_all #all_simulated_time_series




# uncomment the following if running in non-jupyter python
if __name__ == '__main__':
    start_time = datetime.now()
    start_time_ = time.time()
    '''
    # Suggestion by Anderew
    USe
    REXP,ZPERC, ZPERC
    PBASE:  LZFPM, LZFSM, LZPK, and LZSK
    PFREE 
    
    Remove
    UZK, UZFWM, and ADIMP, PCTIM 
    '''
    '''
    param_ranges = {
        'UZTWM': [10.0, 300.0,True], 
        'UZFWM': [5.0, 150.0,False],#-
        'LZTWM': [10.0, 500.0,True],
        'LZFPM': [10.0, 1000,True], #*
        'LZFSM': [5.0, 400.0,True],#*
        'ADIMP': [0.01, 0.5,False],#-
        'PCTIM': [0.1, 0.5,True],
        'ZPERC': [0.01, 350,True],
        'REXP': [0.5, 5.0,True], #*
        'PCTP': [0.1, 0.8,True],
        'RIVA': [0.0, 0.3,True],
        'SIDE': [0.05, 0.15,True],
        'LZPK': [0.001, 0.15,True], #*
        'UZK': [0.0, 0.8,False],  #-  
        'PXADJ': [0.5, 1.5,True],
        'PFREE': [0.0, 0.8,True],
        'LZSK': [0.010, 0.35,True], #*
        'EFC': [0.0, 0.8,True],      
        'PEADJ': [0.9, 1.1,True],  
        'RSERV': [0, 0.8,True],
        'PCTIM': [0.02, 0.8,False]  #-  
    }
    '''
        param_ranges = {
        'UZTWM': [10.0, 300.0,True],
        'UZFWM': [5.0, 150.0,True],
        'LZTWM': [10.0, 500.0,True],
        'LZFPM': [10.0, 1000,True],
        'LZFSM': [5.0, 400.0,True],
        'ADIMP': [0.01, 0.5,True],
        'PCTIM': [0.1, 0.5,True],
        'ZPERC': [0.01, 350,True],
        'REXP': [0.5, 5.0,True],
        'PCTP': [0.1, 0.8,True],
        'RIVA': [0.0, 0.3,True],
        'SIDE': [0.05, 0.15,True],
        'LZPK': [0.001, 0.15,True], 
        'UZK': [0.0, 0.8,True],
        'PXADJ': [0.5, 1.5,True],
        'PFREE': [0.0, 0.8,True],
        'LZSK': [0.010, 0.35,True],
        'EFC': [0.0, 0.8,True],      
        'PEADJ': [0.9, 1.1,True],  
        'RSERV': [0, 0.8,True],
        'PCTIM': [0.02, 0.8,True]    
    }

    
    
    

    
    target = "Workflow HEFS_Hindcast Completed"
    

    running_mode = 'genetic_algorithm_search' #  # choose one of  [ 'grid_search', 'randomized_grid_search',  'contineous_range_search', 'genetic_algorithm_search' ]
    
    # set the Grid_Interval parameter below for grid searches to determine the resolution of the grid search
    Grid_Interval = 50
    
    # performance metric changes (e.g., negative output for high r2 and kling gupta efficience) were added at Calib_identifier 10
    Calib_identifier = 40
        
    #expected_number_of_xml_files = 1
    number_of_trials = 2000 # need n+1 number of iteration for n equally spaced grids
    output_results_at_trial_intervals_of  = 5
    weighted_merge_intervals = 3
    
    export_wait_time =  50 # 50 # 54x 3 files500 # for 1566 files  # 7  for 16 files export 20 for 54 
    # Change the 'target_file_count' variable to appropriate values for different simulations intervals and forecast lengths as relevant
    
    target_file_count = # 5 years 3 sites 1566 #159 # for one year 3 locations #1566 # for 10 years 3 stations 159 # for one year 3 locations #15  for one month three locations 54 #1 # 158 # 54
    
        
    for pp in range (10):
        print()
    print('About to run     ', running_mode, ' for parameters')
    if not running_mode == 'contineous_range_search':
        print('With grid resolution equavalent to parameter ranges divided by ', Grid_Interval )
    print()  
    print('The search will be upto ', number_of_trials, ' trials')
    print()
    reconsider_Param_Space_at_iteration = 4
    min_factor,max_factor = 0.6,1.6
    # the following line helps reduce the number of simulated files to be read for comparison with observed ones
    min_date, max_date = pd.to_datetime("2010,01,01"),pd.to_datetime("2020,01,01") # year, day, month
    #min_date, max_date = pd.to_datetime("2017,01,01"),pd.to_datetime("2018,01,01") # year, day, month
    min_date, max_date = pd.to_datetime("2015,01,01"),pd.to_datetime("2020,01,01") # year, day, month
    print('Performance will be evaluated for time series between :')
    print()
    print(min_date, ' and ' , max_date)
    print()
    is_debug_mode = False
    show_results = True
    export_time_series_figures = True
    Display_plot_on_terminal = False

    
 



    # ***** Important **** 
    # change the following line based on the location of the  chps folder on your linux system
    Location_of_the_chps = '/mnt/home/rgeressu/Forecast/Hindcast/'
    
    special_directory = '/mnt/home/rgeressu/UTA_Automated_Calibration/UTA_calibration_files/'
    


    inputs_directory = Location_of_the_chps + 'chps/sa_hefs/Config/ModuleParFiles/'
    # choose one of the two based on whether the hefs or the regular calibration is being done
    #outputs_directory = Location_of_the_chps + 'chps/sa_hefs/Export/hefs/'
    outputs_directory = Location_of_the_chps + 'chps/sa_hefs/Export/'
    '''
    ObsStreamFlow_directory = special_directory + 'ObsStreamFlow/'
    ObsStreamFlow_file = 'observed_streamflows_csv.csv'
    '''
    ObsStreamFlow_file = 'Observed_Flow.csv'
    
    params_tochang_file = 'ParamsToChange_collection.csv'
    
    folderInDirectory = Location_of_the_chps + 'chps/sa_hefs/Config/ModuleParFiles/'
    
    target = "Workflow HEFS_Hindcast Completed"
    log_directory = Location_of_the_chps + 'chps/sa_hefs/'
    log_file = 'log.txt'
    
    Nodes_to_be_calibrated,calibration_link = read_nodes_to_calibrate(special_directory)
   


    # make sure the file all_template_files exists in the directory
    list_address = special_directory + 'all_template_files.txt'
    ParamsToChange = read_ParamsToChange(special_directory,params_tochang_file)
    '''
    print('ParamsToChange contents')
    print(ParamsToChange[['loc','param_Name','Param_tag','Original_value','min_Value','max_Value']])
    '''

    
    df_observed_ = read_observed_flows(special_directory,ObsStreamFlow_file,Nodes_to_be_calibrated,min_date, max_date)

    with open(special_directory + "actions_to_take_.json", "r") as file:
        actions_to_take =json.load(file)
    with open(special_directory + "sac_sma_file_addresses.json", "r") as file:
        addresses_dict =json.load(file)
 
    
    print('Param    ', 'Min    ', 'Max   ','Will be changed?')
    for i, j in param_ranges. items():
        print(i, '    ',j[0],'    ',j[1],'    ',j[2])
        
    # performance_metrics,all_Params_applied,all_simulated_time_series            
    
    performance_metrics,all_Params_applied, time_series_dict_all = runner(Location_of_the_chps, df_observed_, min_factor,max_factor,inputs_directory,outputs_directory,special_directory,log_directory,log_file,target,ParamsToChange,params_tochang_file,list_address,folderInDirectory,number_of_trials,reconsider_Param_Space_at_iteration,is_debug_mode,min_date, max_date, target_file_count, running_mode)
  
    print('performance_metrics')
    print(performance_metrics)
    print('all_Params_applied')
    print(all_Params_applied)
    performance_metrics.to_csv('./Calibration_output/' + 'performance_metrics_' +str(Calib_identifier)+'_'+ str(running_mode) + '_' +str(number_of_trials) + '.csv')
    all_Params_applied.to_csv('./Calibration_output/' + 'all_Params_applied_'+str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '.csv')
    #all_simulated_time_series.to_csv('./Calibration_output/' + 'all_simulated_time_series_' + str(running_mode) + '_' +str(number_of_trials) + '.csv')
    # Write the data to a JSON file
    with open('./Calibration_output/' + 'time_series_dict_all_' +str(Calib_identifier)+'_' + str(running_mode) + '_' +str(number_of_trials) + '.json', 'w') as json_file:
        json.dump(time_series_dict_all, json_file, indent=4)
                    
    ending_time = datetime.now()
    ending_time_ = time.time()
    print(' Program started at :' ,start_time )
    print(' And finsished at : ',  ending_time)

    print(f"--- {(ending_time_ - start_time_)/60:.2f} minutes ---")
    #all_diff.to_csv('all_diff_from_original_param_values.csv')
