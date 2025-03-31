# Performance Metric Parameters

## Overview
The PerformanceMetricParameters system manages the configuration and input parameters for performance metrics in the model evaluation framework. It handles parsing and storing metric parameters from configuration files.

## Class Details

### PerformanceMetricParameters Class
Located in `src/model_evaluation/PerformanceMetricParameters.cxx`

#### Key Components

##### Data Structure
- `name`: String identifier for the metric
- `type`: String specifying the metric type
- `tsInputs`: Vector of time series input pairs (tsType, tsName)

##### Static Functions
`parsePerformanceMetricParameters()`
- **Purpose**: Parses metric parameters from configuration file content
- **Parameters**:
  - `first_line`: Array of tokens from the first line
  - `first_line_ntokens`: Number of tokens in first line
  - `content`: Array of content lines
  - `content_num_lines`: Number of content lines
- **Returns**: Status code (STATUS_SUCCESS on success)

#### Parameter File Format
```
MetricName MetricType
tsType1 tsName1
tsType2 tsName2
...
```

#### Error Handling
- Validates parameter line format (expects 3 parts)
- Checks for duplicate metric configurations
- Uses logging system for error reporting

## Integration with Evaluation System
- Parameters are stored in Evaluation class's static member
- Accessible through getter/setter methods in Evaluation class
- Used by specific metric implementations (RMSE, Reliability)

## Usage Example
```cpp
// Configuration file format
RMSE FlowMetric
Simulated Flow1
Observed Flow2

// Code usage
char* first_line[] = {"Metric", "RMSE", "FlowMetric"};
char* content[] = {"Simulated Flow1", "Observed Flow2"};
int status = parsePerformanceMetricParameters(first_line, 3, content, 2);
```