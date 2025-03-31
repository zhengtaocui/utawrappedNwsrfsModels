# Root Mean Square Error (RMSE) Implementation

## Overview
The RMSE (Root Mean Square Error) implementation provides a statistical measure of the differences between simulated and observed values.

## Class Details

### RMSE Class
Located in `src/model_evaluation/RMSE.cxx`

#### Methods
- `calculate(vector<float> const& simulated, vector<float> const& observed)`: 
  - Calculates RMSE between two time series
  - Requires equal-length vectors
  - Returns square root of the mean squared differences

#### Error Handling
- Throws runtime_error if vectors have different sizes
- Throws runtime_error when called with single argument

### RMSEFactory Class
Located in `src/model_evaluation/RMSEFactory.cxx`

#### Methods
- `createEvaluation()`: Creates a new RMSE instance
- `clone()`: Creates a copy of the factory

## Usage Example
```cpp
auto factory = RMSEFactory();
auto metric = factory.createEvaluation();
vector<float> simulated = {1.0, 2.0, 3.0};
vector<float> observed = {1.1, 2.1, 3.1};
float rmse = metric->calculate(simulated, observed);
```