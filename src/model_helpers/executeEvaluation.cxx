#include <iostream>
#include <algorithm>
#include <memory>
#include <numeric>
#include <cstring>
#include "resj_main.h"
#include "RegularTSHelper.h"
#include "Evaluation.h"
#include <map>
#include <chrono>
#include <ctime>
#include <fstream>

std::string splitAndRetainRightSide(const std::string &perf_str)
{
    size_t pos = perf_str.find('_');
    if (pos != std::string::npos)
    {
        return perf_str.substr(pos + 1);
    }
    return perf_str;
}


int getStepFromInterval(const std::string &interval)
{
    if (interval == "hourly")
    {
        return 1;
    }
    else if (interval == "3hourly")
    {
        return 3;
    }
    else if (interval == "6hourly")
    {
        return 6;
    }
    else if (interval == "12hourly")
    {
        return 12;
    }
    else if (interval == "daily")
    {
        return 24;
    }
    else if (interval == "3day")
    {
        return 72;
    }
    else if (interval == "weekly")
    {
        return 168;
    }
    else if (interval == "biweekly")
    {
        return 336;
    }
    else if (interval == "monthly")
    {
        return 720;
    }
    else if (interval == "yearly")
    {
        return 8760;
    }
    return 1; // Default to hourly if unknown
}
std::vector<float> aggregateTimeSeries(const std::vector<float> &data, const int &step)
{
   std::vector<float> aggregatedData;
 

   
   for (size_t i = 0; i < data.size(); i += step)
   {
      float sum = 0.0f;
      for (size_t j = i; j < i + step && j < data.size(); ++j)
      {
         sum += data[j];
      }
      aggregatedData.push_back(sum);
   }

   return aggregatedData;
}

void calculateAggregatedPerformanceOneInput(std::vector<float> const &obs_rel, const std::string &name, std::string operation)
{
    std::string performanceMetricFileName = getPerformanceMetricFileName();
    std::ofstream outFile( performanceMetricFileName, std::ios::app);
    size_t pos = operation.find('_');
    std::string interval = "hourly"; // Default interval

    if (pos != std::string::npos)
    {
        interval = operation.substr(pos + 1);
        operation = operation.substr(0, pos);
    }

    int step = getStepFromInterval(interval);
    // std::cerr << " in calculateAggregatedPerformanceOneInput operation and interval set to " << operation << " " << interval << std::endl;
    std::vector<float> aggregatedData = aggregateTimeSeries(obs_rel, step);

    if (operation == "SUM")
    {
        float sum = std::accumulate(aggregatedData.begin(), aggregatedData.end(), 0.0f);
        // std::cerr << "Sum: " << sum << std::endl;
        outFile << name << "Sum: " << sum << std::endl;
    }
    else if (operation == "MAX")
    {
        float max_val = *std::max_element(aggregatedData.begin(), aggregatedData.end());
        // std::cerr << "Max: " << max_val << std::endl;
        outFile << name << "Max: " << max_val << std::endl;
    }
    else if (operation == "MIN")
    {
        float min_val = *std::min_element(aggregatedData.begin(), aggregatedData.end());
        // std::cerr << "Min: " << min_val << std::endl;
        outFile << name << "Min: " << min_val << std::endl;
    }
    else if (operation == "MEAN")
    {
        float mean = std::accumulate(aggregatedData.begin(), aggregatedData.end(), 0.0f) / aggregatedData.size();
        // std::cerr << "Mean: " << mean << std::endl;
        outFile << name << "Mean: " << mean << std::endl;
    }
    else if (operation == "STDDEV")
    {
        float mean = std::accumulate(aggregatedData.begin(), aggregatedData.end(), 0.0f) / aggregatedData.size();
        float sq_sum = std::inner_product(aggregatedData.begin(), aggregatedData.end(), aggregatedData.begin(), 0.0f);
        float stddev = std::sqrt(sq_sum / aggregatedData.size() - mean * mean);
        // std::cerr << "Standard Deviation: " << stddev << std::endl;
        outFile << name << "Standard Deviation: " << stddev << std::endl;
    }
    else if (operation == "10_PERCENTILE")
    {
        float percentile = 10;
        std::vector<float> sorted_obs = aggregatedData;
        std::sort(sorted_obs.begin(), sorted_obs.end());
        size_t index = static_cast<size_t>(percentile / 100.0 * (sorted_obs.size() - 1));
        // std::cerr << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
        outFile << name << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
    }
    else if (operation == "90_PERCENTILE")
    {
        float percentile = 90;
        std::vector<float> sorted_obs = aggregatedData;
        std::sort(sorted_obs.begin(), sorted_obs.end());
        size_t index = static_cast<size_t>(percentile / 100.0 * (sorted_obs.size() - 1));
        // std::cerr << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
        outFile << name << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
    }
    else
    {
        std::cerr << "Unknown operation: " << operation << std::endl;
        outFile << "Unknown operation: " << operation << std::endl;
    }
    outFile.close();
}

void calculatePerformanceOneInput(std::vector<float> const &obs_rel, const std::string &name, const std::string &operation)
{
    std::string performanceMetricFileName = getPerformanceMetricFileName();
    std::ofstream outFile(performanceMetricFileName, std::ios::app);
    if (operation == "SUM")
    {
        float sum = std::accumulate(obs_rel.begin(), obs_rel.end(), 0.0f);
        // std::cerr << "Sum: " << sum << std::endl;
        outFile << name << "Sum: " << sum << std::endl;
    }
    else if (operation == "MAX")
    {
        float max_val = *std::max_element(obs_rel.begin(), obs_rel.end());
        // std::cerr << "Max: " << max_val << std::endl;
        outFile << name  << "Max: " << max_val << std::endl;
    }
    else if (operation == "MIN")
    {
        float min_val = *std::min_element(obs_rel.begin(), obs_rel.end());
        // std::cerr << "Min: " << min_val << std::endl;
        outFile  << name << "Min: " << min_val << std::endl;
    }
    else if (operation == "MEAN")
    {
        float mean = std::accumulate(obs_rel.begin(), obs_rel.end(), 0.0f) / obs_rel.size();
        // std::cerr << "Mean: " << mean << std::endl;
        outFile  << name << "Mean: " << mean << std::endl;
    }
    else if (operation == "STDDEV")
    {
        float mean = std::accumulate(obs_rel.begin(), obs_rel.end(), 0.0f) / obs_rel.size();
        float sq_sum = std::inner_product(obs_rel.begin(), obs_rel.end(), obs_rel.begin(), 0.0f);
        float stddev = std::sqrt(sq_sum / obs_rel.size() - mean * mean);
        // std::cerr << "Standard Deviation: " << stddev << std::endl;
        outFile  << name << "Standard Deviation: " << stddev << std::endl;
    }
    else if (operation == "10_PERCENTILE")
    {
        float percentile = 10;
        std::vector<float> sorted_obs = obs_rel;
        std::sort(sorted_obs.begin(), sorted_obs.end());
        size_t index = static_cast<size_t>(percentile / 100.0 * (sorted_obs.size() - 1));
        // std::cerr << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
        outFile  << name << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
    }
    else if (operation == "90_PERCENTILE")
    {
        float percentile = 90;
        std::vector<float> sorted_obs = obs_rel;
        std::sort(sorted_obs.begin(), sorted_obs.end());
        size_t index = static_cast<size_t>(percentile / 100.0 * (sorted_obs.size() - 1));
        // std::cerr << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
        outFile  << name << percentile << "th Percentile: " << sorted_obs[index] << std::endl;
    }
    else
    {
        // std::cerr << "Unknown operation: " << operation << std::endl;
        outFile << "Unknown operation: " << operation << std::endl;
    }
    outFile.close();
}
void calculateAggregatedPerformanceTwoInputs(std::vector<float> const &obs_rel,
                                             std::vector<float> const &sim_rel,const std::string &name1, const std::string &name2, const std::string &operation)
{
    std::string performanceMetricFileName = getPerformanceMetricFileName();
    std::ofstream outFile(performanceMetricFileName, std::ios::app);
    // std::cerr << "Entering calculateAggregatedPerformanceTwoInputs " << operation << std::endl;
    if (obs_rel.size() != sim_rel.size())
    {
        std::cerr << "Error: Observed and simulated time series must have the same length." << std::endl;
        return;
    }

   std::string interval = "monthly"; // Hard-coded interval
    int step = getStepFromInterval(interval);
    std::vector<float> aggregatedSim = aggregateTimeSeries(sim_rel, step);
    std::vector<float> aggregatedObs = aggregateTimeSeries(obs_rel, step);
 

    if (operation == "MAE")
    {
        float mae = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            mae += std::abs(aggregatedObs[i] - aggregatedSim[i]);
        }
        mae /= aggregatedObs.size();
        // std::cerr << "Mean Absolute Error (MAE): " << mae << std::endl;
        outFile  << name1 <<"_" << name2 << "Mean Absolute Error (MAE): " << mae << std::endl;
    }
    else if (operation == "RMSE")
    {
        float rmse = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            rmse += std::pow(aggregatedObs[i] - aggregatedSim[i], 2);
        }
        rmse = std::sqrt(rmse / aggregatedObs.size());
        // std::cerr << "Root Mean Square Error (RMSE): " << rmse << std::endl;
        outFile  << name1 <<"_" << name2 << "Root Mean Square Error (RMSE): " << rmse << std::endl;
    }
    else if (operation == "NSE")
    {
        float mean_obs = std::accumulate(aggregatedObs.begin(), aggregatedObs.end(), 0.0f) / aggregatedObs.size();
        float numerator = 0.0f;
        float denominator = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            numerator += std::pow(aggregatedObs[i] - aggregatedSim[i], 2);
            denominator += std::pow(aggregatedObs[i] - mean_obs, 2);
        }
        float nse = 1 - (numerator / denominator);
        // std::cerr << "Nash-Sutcliffe Efficiency (NSE): " << nse << std::endl;
        outFile << name1 <<"_" << name2<< "Nash-Sutcliffe Efficiency (NSE): " << nse << std::endl;
    }
    else if (operation == "PBIAS")
    {
        float sum_diff = 0.0f;
        float sum_obs = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            sum_diff += aggregatedObs[i] - aggregatedSim[i];
            sum_obs += aggregatedObs[i];
        }
        float pbias = (sum_diff / sum_obs) * 100;
        // std::cerr << "Percent Bias (PBIAS): " << pbias << "%" << std::endl;
        outFile  << name1 <<"_" << name2 << "Percent Bias (PBIAS): " << pbias << "%" << std::endl;
    }
    else if (operation == "R2")
    {
        float mean_obs = std::accumulate(aggregatedObs.begin(), aggregatedObs.end(), 0.0f) / aggregatedObs.size();
        float mean_sim = std::accumulate(aggregatedSim.begin(), aggregatedSim.end(), 0.0f) / aggregatedSim.size();
        float numerator = 0.0f;
        float denominator_obs = 0.0f;
        float denominator_sim = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            numerator += (aggregatedObs[i] - mean_obs) * (aggregatedSim[i] - mean_sim);
            denominator_obs += std::pow(aggregatedObs[i] - mean_obs, 2);
            denominator_sim += std::pow(aggregatedSim[i] - mean_sim, 2);
        }
        float r2 = std::pow(numerator / std::sqrt(denominator_obs * denominator_sim), 2);
        // std::cerr << "Coefficient of Determination (R²): " << r2 << std::endl;
        outFile  << name1 <<"_" << name2 << "Coefficient of Determination (R²): " << r2 << std::endl;
    }
    else if (operation == "CD")
    {
        float sum_deficit = 0.0f;
        float sum_obs = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            if (aggregatedObs[i] > aggregatedSim[i])
            {
                sum_deficit += aggregatedObs[i] - aggregatedSim[i];
            }
            sum_obs += aggregatedObs[i];
        }
        float cd = sum_deficit / sum_obs;
        // std::cerr << "Coefficient of Deficit (CD): " << cd << std::endl;
        outFile << name1 <<"_" << name2 << "Coefficient of Deficit (CD): " << cd << std::endl;
    }
    else if (operation == "MD")
    {
        float max_deficit = 0.0f;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            if (aggregatedObs[i] > aggregatedSim[i])
            {
                float deficit = aggregatedObs[i] - aggregatedSim[i];
                if (deficit > max_deficit)
                {
                    max_deficit = deficit;
                }
            }
        }
        // std::cerr << "Maximum Deficit (MD): " << max_deficit << std::endl;
        outFile << name1 <<"_" << name2 << "Maximum Deficit (MD): " << max_deficit << std::endl;
    }
    else if (operation == "RELIABILITY")
    {
        int count = 0;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            if (aggregatedSim[i] >= aggregatedObs[i])
            {
                count++;
            }
        }
        float reliability = static_cast<float>(count) / aggregatedObs.size();
        // std::cerr << "Reliability: " << reliability << std::endl;
        outFile  << name1 <<"_" << name2  << "Reliability: " << reliability << std::endl;
    }
    else if (operation == "RESILIENCE")
    {
        int failure_count = 0;
        int recovery_count = 0;
        bool in_failure = false;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            if (aggregatedSim[i] < aggregatedObs[i])
            {
                in_failure = true;
                failure_count++;
            }
            else if (in_failure)
            {
                in_failure = false;
                recovery_count++;
            }
        }
        float resilience = static_cast<float>(recovery_count) / failure_count;
        // std::cerr << "Resilience: " << resilience << std::endl;
        outFile  << name1 <<"_" << name2 << "Resilience: " << resilience << std::endl;
    }
    else if (operation == "VULNERABILITY")
    {
        float total_deficit = 0.0f;
        int failure_count = 0;
        for (size_t i = 0; i < aggregatedObs.size(); ++i)
        {
            if (aggregatedSim[i] < aggregatedObs[i])
            {
                total_deficit += (aggregatedObs[i] - aggregatedSim[i]);
                failure_count++;
            }
        }
        float vulnerability = total_deficit / failure_count;
        // std::cerr << "Vulnerability: " << vulnerability << std::endl;
        outFile  << name1 <<"_" << name2 << "Vulnerability: " << vulnerability << std::endl;
    }
    else
    {
        // std::cerr << "Unknown operation: " << operation << std::endl;
        outFile << "Unknown operation: " << operation << std::endl;
    }
    outFile.close();
}

void calculatePerformanceTwoInputs(std::vector<float> const &obs_rel,
                                   std::vector<float> const &sim_rel, const std::string &name1, const std::string &name2, const std::string &operation)
{
    std::string performanceMetricFileName = getPerformanceMetricFileName();
    std::ofstream outFile( performanceMetricFileName, std::ios::app);
    // std::cerr << "Entering calculatePerformanceTwoInputs " << operation << std::endl;
    if (obs_rel.size() != sim_rel.size())
    {
        std::cerr << "Error: Observed and simulated time series must have the same length." << std::endl;
        return;
    }

    if (operation == "MAE")
    {
        float mae = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            mae += std::abs(obs_rel[i] - sim_rel[i]);
        }
        mae /= obs_rel.size();
        // std::cerr << "Mean Absolute Error (MAE): " << mae << std::endl;
        outFile << name1 << "_" << name2 << "Mean Absolute Error (MAE): " << mae << std::endl;
    }
    else if (operation == "RMSE")
    {
        float rmse = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            rmse += std::pow(obs_rel[i] - sim_rel[i], 2);
        }
        rmse = std::sqrt(rmse / obs_rel.size());
        // std::cerr << "Root Mean Square Error (RMSE): " << rmse << std::endl;
        outFile << name1 << "_" << name2<< "Root Mean Square Error (RMSE): " << rmse << std::endl;
    }
    else if (operation == "NSE")
    {
        float mean_obs = std::accumulate(obs_rel.begin(), obs_rel.end(), 0.0f) / obs_rel.size();
        float numerator = 0.0f;
        float denominator = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            numerator += std::pow(obs_rel[i] - sim_rel[i], 2);
            denominator += std::pow(obs_rel[i] - mean_obs, 2);
        }
        float nse = 1 - (numerator / denominator);
        // std::cerr << "Nash-Sutcliffe Efficiency (NSE): " << nse << std::endl;
        outFile << name1 << "_" << name2 << "Nash-Sutcliffe Efficiency (NSE): " << nse << std::endl;
    }
    else if (operation == "PBIAS")
    {
        float sum_diff = 0.0f;
        float sum_obs = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            sum_diff += obs_rel[i] - sim_rel[i];
            sum_obs += obs_rel[i];
        }
        float pbias = (sum_diff / sum_obs) * 100;
        // std::cerr << "Percent Bias (PBIAS): " << pbias << "%" << std::endl;
        outFile << name1 << "_" << name2 << "Percent Bias (PBIAS): " << pbias << "%" << std::endl;
    }
    else if (operation == "R2")
    {
        float mean_obs = std::accumulate(obs_rel.begin(), obs_rel.end(), 0.0f) / obs_rel.size();
        float mean_sim = std::accumulate(sim_rel.begin(), sim_rel.end(), 0.0f) / sim_rel.size();
        float numerator = 0.0f;
        float denominator_obs = 0.0f;
        float denominator_sim = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            numerator += (obs_rel[i] - mean_obs) * (sim_rel[i] - mean_sim);
            denominator_obs += std::pow(obs_rel[i] - mean_obs, 2);
            denominator_sim += std::pow(sim_rel[i] - mean_sim, 2);
        }
        float r2 = std::pow(numerator / std::sqrt(denominator_obs * denominator_sim), 2);
        // std::cerr << "Coefficient of Determination (R²): " << r2 << std::endl;
        outFile << name1 << "_" << name2 << "Coefficient of Determination (R²): " << r2 << std::endl;
    }
    else if (operation == "CD")
    {
        float sum_deficit = 0.0f;
        float sum_obs = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            if (obs_rel[i] > sim_rel[i])
            {
                sum_deficit += obs_rel[i] - sim_rel[i];
            }
            sum_obs += obs_rel[i];
        }
        float cd = sum_deficit / sum_obs;
        // std::cerr << "Coefficient of Deficit (CD): " << cd << std::endl;
        outFile << name1 << "_" << name2 << "Coefficient of Deficit (CD): " << cd << std::endl;
    }
    else if (operation == "MD")
    {
        float max_deficit = 0.0f;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            if (obs_rel[i] > sim_rel[i])
            {
                float deficit = obs_rel[i] - sim_rel[i];
                if (deficit > max_deficit)
                {
                    max_deficit = deficit;
                }
            }
        }
        // std::cerr << "Maximum Deficit (MD): " << max_deficit << std::endl;
        outFile << name1 << "_" << name2 << "Maximum Deficit (MD): " << max_deficit << std::endl;
    }
    else if (operation == "RELIABILITY")
    {
        int count = 0;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            if (sim_rel[i] >= obs_rel[i])
            {
                count++;
            }
        }
        float reliability = static_cast<float>(count) / obs_rel.size();
        // std::cerr << "Reliability: " << reliability << std::endl;
        outFile << name1 << "_" << name2 << "Reliability: " << reliability << std::endl;
    }
    else if (operation == "RESILIENCE")
    {
        int failure_count = 0;
        int recovery_count = 0;
        bool in_failure = false;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            if (sim_rel[i] < obs_rel[i])
            {
                in_failure = true;
                failure_count++;
            }
            else if (in_failure)
            {
                in_failure = false;
                recovery_count++;
            }
        }
        float resilience = static_cast<float>(recovery_count) / failure_count;
        // std::cerr << "Resilience: " << resilience << std::endl;
        outFile << name1 << "_" << name2 << "Resilience: " << resilience << std::endl;
    }
    else if (operation == "VULNERABILITY")
    {
        float total_deficit = 0.0f;
        int failure_count = 0;
        for (size_t i = 0; i < obs_rel.size(); ++i)
        {
            if (sim_rel[i] < obs_rel[i])
            {
                total_deficit += (obs_rel[i] - sim_rel[i]);
                failure_count++;
            }
        }
        float vulnerability = total_deficit / failure_count;
        // std::cerr << "Vulnerability: " << vulnerability << std::endl;
        outFile << name1 << "_" << name2 << "Vulnerability: " << vulnerability << std::endl;
    }
    else
    {
        // std::cerr << "Unknown operation: " << operation << std::endl;
        outFile << "Unknown operation: " << operation << std::endl;
    }
    outFile.close();
}

void performanceWrapperOneInput(char *obs_id, char *sim_id,
                                char *type, int timestep, int totalNumOfTimeSteps,
                                float *DataArray, int obs_offset,
                                int obs_isOutput, const char *perf)
{
//    std::cerr << "Entering performanceWrapperOneInput" << std::endl;
//    std::cerr << "obs_id: " << obs_id << ", type: " << type << ", timestep: " << timestep << ", totalNumOfTimeSteps: " << totalNumOfTimeSteps << std::endl;

   auto obs_ts = makeRegularTSHelper<TimeSeries>(
       obs_id, type, timestep,
       totalNumOfTimeSteps, DataArray,
       obs_offset, obs_isOutput);
   std::string perf_str(perf);
   std::transform(perf_str.begin(), perf_str.end(), perf_str.begin(), ::toupper);

   if (perf_str.find("AGG") != std::string::npos)
   {
      perf_str = splitAndRetainRightSide(perf_str);
    //   std::cerr << "perf_str: " << perf_str << std::endl;
    std::string name_str(obs_id);
    calculateAggregatedPerformanceOneInput(obs_ts.getValueCopy(), name_str, perf_str);      
   }
   else
   {
    calculatePerformanceOneInput(obs_ts.getValueCopy(), std::string(obs_id), perf_str);
   }
//    std::cerr << "Exiting performanceWrapperOneInput" << std::endl;
}

void performanceWrapperTwoInputs(char *obs_id, char *sim_id,
                                 char *type, int timestep, int totalNumOfTimeSteps,
                                 float *DataArray, int obs_offset, int sim_offset,
                                 int obs_isOutput, int sim_isOutput, const char *perf)
{
//    std::cerr << "Entering performanceWrapperTwoInputs" << std::endl;
//    std::cerr << "obs_id: " << obs_id << ", sim_id: " << sim_id << ", type: " << type << ", timestep: " << timestep << ", totalNumOfTimeSteps: " << totalNumOfTimeSteps << std::endl;

   auto obs_ts = makeRegularTSHelper<TimeSeries>(
       obs_id, type, timestep,
       totalNumOfTimeSteps, DataArray,
       obs_offset, obs_isOutput);

   auto sim_ts = makeRegularTSHelper<TimeSeries>(
       sim_id, type, timestep,
       totalNumOfTimeSteps, DataArray,
       sim_offset, sim_isOutput);

   std::string perf_str(perf);
   std::transform(perf_str.begin(), perf_str.end(), perf_str.begin(), ::toupper);

   if (perf_str.find("AGG") != std::string::npos)
   {
      perf_str = splitAndRetainRightSide(perf_str);
    //   std::cerr << "perf_str: " << perf_str << std::endl;
      calculateAggregatedPerformanceTwoInputs(obs_ts.getValueCopy(),
                                              sim_ts.getValueCopy(), obs_id,  sim_id, perf_str);


   }
   else
   {
      calculatePerformanceTwoInputs(obs_ts.getValueCopy(),
                                    sim_ts.getValueCopy(), obs_id,  sim_id, perf_str);
   }

   // calculatePerformanceTwoInputs(obs_ts.getValueCopy(),
   //                               sim_ts.getValueCopy(), perf);
//    std::cerr << "Exiting performanceWrapperTwoInputs" << std::endl;
}

void executeEvaluation(int numTimeSeries, char **dataID, char **dataType,
                       int *timeStep, int *desiredTimeStep,
                       float *Darray, int *Dindex, int *tsInOut)
{
//    std::cerr << "Entering evaluationWrapper" << std::endl;
//    std::cerr << "numTimeSeries: " << numTimeSeries << std::endl;

   auto metrics = Evaluation::getPerformanceMetricParameters();
   for_each(metrics.begin(), metrics.end(),
            [&](PerformanceMetricParameters pmp)
            {
            //    std::cerr << "name = " << pmp.name << std::endl;
            //    std::cerr << "type = " << pmp.type << std::endl;
               // Find the indices for the observed and simulated time series
               int observedIndex = -1;
               int simulatedIndex = -1;
               int numberOfTimeSeries = pmp.tsInputs.size();
            //    std::cerr << "numberOfTimeSeries = " << numberOfTimeSeries << std::endl;
               for (int i = 0; i < numTimeSeries; i++)
               {
                  for (const auto &tsInput : pmp.tsInputs)
                  {
                    //  std::cerr << "looking for = " << tsInput.second.c_str() << " and " << tsInput.first.c_str() << std::endl;

                    //  std::cerr << "Checking dataID[" << i << "] = " << dataID[i] << ", dataType[" << i << "] = " << dataType[i] << " input(observed) if 1 " << tsInOut[i] << std::endl;
                     if ((strcmp(dataID[i], tsInput.second.c_str()) == 0) && (strcmp(dataType[i], tsInput.first.c_str()) == 0))
                     {
                        if (tsInOut[i] == 1)
                        {
                        //    std::cerr << "Found observedIndex: " << i << std::endl;
                           observedIndex = i;
                        }
                        else if (tsInOut[i] == 0)
                        {
                        //    std::cerr << "Found simulatedIndex: " << i << std::endl;
                           simulatedIndex = i;
                        }
                     }
                  }
               }
               if (observedIndex != -1 && simulatedIndex != -1 && numberOfTimeSeries == 2)
               {
                //   std::cerr << "Calling performanceWrapperTwoInputs" << std::endl;
                  performanceWrapperTwoInputs(dataID[observedIndex], dataID[simulatedIndex],
                                              dataType[observedIndex], timeStep[observedIndex], desiredTimeStep[observedIndex],
                                              Darray, Dindex[observedIndex], Dindex[simulatedIndex],
                                              tsInOut[observedIndex], tsInOut[simulatedIndex], pmp.type.c_str());
               }
               else if (((observedIndex + simulatedIndex) > -2) && numberOfTimeSeries == 1)
               {
                  if (observedIndex != -1)
                  {
                    //  std::cerr << "Calling performanceWrapperOneInput with observed index " << observedIndex << std::endl;
                     performanceWrapperOneInput(dataID[observedIndex], nullptr,
                                                dataType[observedIndex], timeStep[observedIndex], desiredTimeStep[observedIndex],
                                                Darray, Dindex[observedIndex],
                                                tsInOut[observedIndex], pmp.type.c_str());
                  }
                  else if (simulatedIndex != -1)
                  {
                    //  std::cerr << "Calling performanceWrapperOneInput with simulated timeseries index " << simulatedIndex << std::endl;
                     performanceWrapperOneInput(dataID[simulatedIndex], nullptr,
                                                dataType[simulatedIndex], timeStep[simulatedIndex], desiredTimeStep[simulatedIndex],
                                                Darray, Dindex[simulatedIndex],
                                                tsInOut[simulatedIndex], pmp.type.c_str());
                  }
               }
               else
               {
                  
                  std::cerr << "Error: Unable to find time series indices for performance metric\n";
               }
            });

}
