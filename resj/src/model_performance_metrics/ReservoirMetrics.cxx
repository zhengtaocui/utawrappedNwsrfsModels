#include "ReservoirMetrics.h"
#include <fstream>
#include <sstream>
#include <algorithm>
#include <numeric>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <stdexcept>
// #include <Logger.h>

// ReservoirMetrics::ReservoirMetrics(const std::string &parameter_file, Logger::Level logLevel)
ReservoirMetrics::ReservoirMetrics(const std::string &parameter_file)
// : logger("log.txt", logLevel)
{
    load_parameters(parameter_file);

    // Initialize metric calculation functions
    metric_functions["total_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_total_deficit(deficits); };
    metric_functions["total_percentage_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_total_percentage_deficit(deficits, demand); };
    metric_functions["max_daily_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_max_daily_deficit(deficits); };
    metric_functions["max_daily_percentage_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_max_daily_percentage_deficit(deficits, demand); };
    metric_functions["max_weekly_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_max_weekly_deficit(deficits); };
    metric_functions["max_monthly_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_max_monthly_deficit(deficits); };
    metric_functions["reliability"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_reliability(deficits); };
    metric_functions["resilience"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_resilience(deficits); };
    metric_functions["vulnerability"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_vulnerability(deficits, demand); };
    metric_functions["sustainability_index"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_sustainability_index(deficits, demand); };
    metric_functions["shortage_index"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_shortage_index(deficits, demand); };
    metric_functions["max_deficit_duration"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return static_cast<double>(this->calculate_max_deficit_duration(deficits)); };
    metric_functions["avg_deficit_duration"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_avg_deficit_duration(deficits); };
    metric_functions["deficit_frequency"] = [this](const std::vector<double> &deficits, const std::vector<double> &)
    { return this->calculate_deficit_frequency(deficits); };
    metric_functions["env_flow_compliance"] = [this](const std::vector<double> &release, const std::vector<double> &)
    { return this->calculate_env_flow_compliance(release, 0.0); };
    metric_functions["total_squared_normalized_deficit"] = [this](const std::vector<double> &deficits, const std::vector<double> &demand)
    { return this->calculate_total_squared_normalized_deficit(deficits, demand); };
    metric_functions["total_squared_normalized_exceedance"] = [this](const std::vector<double> &release, const std::vector<double> &demand)
    { return this->calculate_total_squared_normalized_exceedance(release, demand); };
}

// void ReservoirMetrics::load_parameters(const std::string &filename)
// {
//     std::ifstream file(filename);
//     if (!file.is_open())
//     {
//         // logger.log(Logger::Level::ERROR, "Unable to open file: " + filename);
//         throw std::runtime_error("Unable to open file: " + filename);
//     }

//     std::string line;
//     while (std::getline(file, line))
//     {
//         if (line.find("Reservoir") != std::string::npos)
//         {
//             // Reservoir res;
//             res.name = line;
//             try
//             {
//                 res.loadParameters(filename);
//                 reservoirs.push_back(res);
//                 // logger.log(Logger::Level::INFO, "Loaded reservoir: " + res.name);
//             }
//             catch (const std::exception &e)
//             {
//                 continue;
//                 // logger.log(Logger::Level::ERROR, "Error loading reservoir " + res.name + ": " + e.what());
//             }
//         }
//     }

//     // logger.log(Logger::Level::INFO, "Finished loading parameters from " + filename);
// }

void ReservoirMetrics::calculate_metrics(const std::string &demand_file, const std::string &release_file)
{
    std::vector<double> demand, release;
    load_time_series(demand_file, demand);
    load_time_series(release_file, release);

    std::vector<double> deficits = calculate_deficits(demand, release);

    for (const auto &reservoir : reservoirs)
    {
        std::vector<MetricResult> results;
        for (const auto &metric : metrics_to_calculate[reservoir.name])
        {
            auto it = metric_functions.find(metric);
            if (it != metric_functions.end())
            {
                double result = it->second(this, deficits, demand);
                results.push_back({metric, result});
            }
        }
        calculated_metrics[reservoir.name] = results;
    }
}

void ReservoirMetrics::load_time_series(const std::string &filename, std::vector<double> &values)
{
    std::ifstream file(filename);
    if (!file.is_open())
    {
        throw std::runtime_error("Unable to open file: " + filename);
    }

    std::string line;
    while (std::getline(file, line))
    {
        std::istringstream iss(line);
        double value;
        if (iss >> value)
        {
            values.push_back(value);
        }
    }
}

std::vector<double> ReservoirMetrics::calculate_deficits(const std::vector<double> &demand, const std::vector<double> &release) const
{
    std::vector<double> deficits;
    for (size_t i = 0; i < demand.size(); ++i)
    {
        deficits.push_back(std::max(0.0, demand[i] - release[i]));
    }
    return deficits;
}

void ReservoirMetrics::print_metrics() const
{
    for (const auto &reservoir : reservoirs)
    {
        std::cout << "Metrics for " << reservoir.name << ":\n";
        for (const auto &metric : calculated_metrics.at(reservoir.name))
        {
            std::cout << std::setw(40) << std::left << metric.name << ": " << std::fixed << std::setprecision(2) << metric.value << "\n";
        }
        std::cout << "\n";
    }
}

void ReservoirMetrics::save_metrics_to_csv(const std::string &filename) const
{
    std::ofstream file(filename);
    if (!file.is_open())
    {
        throw std::runtime_error("Unable to open file for writing: " + filename);
    }

    file << "Reservoir,Metric,Value\n";
    for (const auto &reservoir : reservoirs)
    {
        for (const auto &metric : calculated_metrics.at(reservoir.name))
        {
            file << reservoir.name << "," << metric.name << "," << std::fixed << std::setprecision(2) << metric.value << "\n";
        }
    }
}

// Metric calculation functions
double ReservoirMetrics::calculate_total_deficit(const std::vector<double> &deficits) const
{
    return std::accumulate(deficits.begin(), deficits.end(), 0.0);
}

double ReservoirMetrics::calculate_total_percentage_deficit(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double total_deficit = calculate_total_deficit(deficits);
    double total_demand = std::accumulate(demand.begin(), demand.end(), 0.0);
    return (total_deficit / total_demand) * 100.0;
}

double ReservoirMetrics::calculate_max_daily_deficit(const std::vector<double> &deficits) const
{
    return *std::max_element(deficits.begin(), deficits.end());
}

double ReservoirMetrics::calculate_max_daily_percentage_deficit(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double max_percentage = 0.0;
    for (size_t i = 0; i < deficits.size(); ++i)
    {
        if (demand[i] > 0)
        {
            double percentage = (deficits[i] / demand[i]) * 100.0;
            max_percentage = std::max(max_percentage, percentage);
        }
    }
    return max_percentage;
}

double ReservoirMetrics::calculate_max_weekly_deficit(const std::vector<double> &deficits) const
{
    double max_weekly = 0.0;
    for (size_t i = 0; i <= deficits.size() - 7; ++i)
    {
        double weekly_sum = std::accumulate(deficits.begin() + i, deficits.begin() + i + 7, 0.0);
        max_weekly = std::max(max_weekly, weekly_sum);
    }
    return max_weekly;
}

double ReservoirMetrics::calculate_max_monthly_deficit(const std::vector<double> &deficits) const
{
    double max_monthly = 0.0;
    for (size_t i = 0; i <= deficits.size() - 30; ++i)
    {
        double monthly_sum = std::accumulate(deficits.begin() + i, deficits.begin() + i + 30, 0.0);
        max_monthly = std::max(max_monthly, monthly_sum);
    }
    return max_monthly;
}

double ReservoirMetrics::calculate_reliability(const std::vector<double> &deficits) const
{
    return 1.0 - (std::count_if(deficits.begin(), deficits.end(), [](double d)
                                { return d > 0; }) /
                  static_cast<double>(deficits.size()));
}

double ReservoirMetrics::calculate_resilience(const std::vector<double> &deficits) const
{
    int failure_periods = 0;
    int recovery_periods = 0;
    bool in_failure = false;

    for (size_t i = 0; i < deficits.size(); ++i)
    {
        if (deficits[i] > 0)
        {
            if (!in_failure)
            {
                failure_periods++;
                in_failure = true;
            }
        }
        else if (in_failure)
        {
            recovery_periods++;
            in_failure = false;
        }
    }

    return (failure_periods > 0) ? static_cast<double>(recovery_periods) / failure_periods : 1.0;
}

double ReservoirMetrics::calculate_vulnerability(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double max_deficit_ratio = 0.0;
    for (size_t i = 0; i < deficits.size(); ++i)
    {
        if (demand[i] > 0)
        {
            double deficit_ratio = deficits[i] / demand[i];
            max_deficit_ratio = std::max(max_deficit_ratio, deficit_ratio);
        }
    }
    return max_deficit_ratio;
}

double ReservoirMetrics::calculate_sustainability_index(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double reliability = calculate_reliability(deficits);
    double resilience = calculate_resilience(deficits);
    double vulnerability = calculate_vulnerability(deficits, demand);

    return (reliability + resilience + (1 - vulnerability)) / 3.0;
}

double ReservoirMetrics::calculate_shortage_index(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double total_shortage = 0.0;
    double total_demand = 0.0;

    for (size_t i = 0; i < deficits.size(); ++i)
    {
        total_shortage += std::pow(deficits[i] / demand[i], 2);
        total_demand += demand[i];
    }

    return 100.0 * std::sqrt(total_shortage / deficits.size());
}

int ReservoirMetrics::calculate_max_deficit_duration(const std::vector<double> &deficits) const
{
    int max_duration = 0;
    int current_duration = 0;

    for (double deficit : deficits)
    {
        if (deficit > 0)
        {
            current_duration++;
            max_duration = std::max(max_duration, current_duration);
        }
        else
        {
            current_duration = 0;
        }
    }

    return max_duration;
}

double ReservoirMetrics::calculate_avg_deficit_duration(const std::vector<double> &deficits) const
{
    int total_duration = 0;
    int deficit_periods = 0;
    int current_duration = 0;

    for (double deficit : deficits)
    {
        if (deficit > 0)
        {
            current_duration++;
        }
        else if (current_duration > 0)
        {
            total_duration += current_duration;
            deficit_periods++;
            current_duration = 0;
        }
    }

    if (current_duration > 0)
    {
        total_duration += current_duration;
        deficit_periods++;
    }

    return (deficit_periods > 0) ? static_cast<double>(total_duration) / deficit_periods : 0.0;
}

double ReservoirMetrics::calculate_deficit_frequency(const std::vector<double> &deficits) const
{
    int deficit_count = std::count_if(deficits.begin(), deficits.end(), [](double d)
                                      { return d > 0; });
    return static_cast<double>(deficit_count) / deficits.size();
}

double ReservoirMetrics::calculate_env_flow_compliance(const std::vector<double> &release, double env_flow_req) const
{
    int compliant_days = std::count_if(release.begin(), release.end(), [env_flow_req](double r)
                                       { return r >= env_flow_req; });
    return static_cast<double>(compliant_days) / release.size();
}

double ReservoirMetrics::calculate_total_squared_normalized_deficit(const std::vector<double> &deficits, const std::vector<double> &demand) const
{
    double total = 0.0;
    for (size_t i = 0; i < deficits.size(); ++i)
    {
        if (demand[i] > 0)
        {
            double normalized_deficit = deficits[i] / demand[i];
            total += normalized_deficit * normalized_deficit;
        }
    }
    return total;
}

double ReservoirMetrics::calculate_total_squared_normalized_exceedance(const std::vector<double> &release, const std::vector<double> &demand) const
{
    double total = 0.0;
    for (size_t i = 0; i < release.size(); ++i)
    {
        if (demand[i] > 0)
        {
            double exceedance = std::max(0.0, release[i] - demand[i]);
            double normalized_exceedance = exceedance / demand[i];
            total += normalized_exceedance * normalized_exceedance;
        }
    }
    return total;
}