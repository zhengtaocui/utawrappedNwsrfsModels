#ifndef PERFORMANCE_METRIC_PARAMETERS_H
#define PERFORMANCE_METRIC_PARAMETERS_H

#include <vector>
#include <string>

// Structure to hold performance metric information
struct PerformanceMetricParameters
{
    std::string name;
    std::string type;
    std::vector<std::pair<std::string, std::string>> tsInputs;
};

// Function to parse performance metrics from a file
int parsePerformanceMetricParameters( char** first_line, 
		                       int const& first_line_ntokens,
		                       char** content, 
		                       int const& content_num_lines  );

#endif // PERFORMANCE_METRIC_PARAMETERS_H
