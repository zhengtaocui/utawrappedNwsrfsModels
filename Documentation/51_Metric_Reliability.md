# Reliability Metric Implementation

## Overview
The Reliability metric calculates the system reliability based on deficit analysis. It provides a measure of how often the system meets its requirements.

## Class Details

### Reliability Class
Located in `src/model_evaluation/Reliability.cxx`

#### Methods
- `calculate(vector<float> const& deficits)`:
  - Calculates reliability based on deficit values
  - Returns (1 - fraction of positive deficits)
  - Range: [0,1] where 1 indicates perfect reliability

#### Error Handling
- Throws runtime_error when called with two arguments
- Handles empty vectors appropriately

### ReliabilityFactory Class
Located in `src/model_evaluation/ReliabilityFactory.cxx`

#### Methods
- `createEvaluation()`: Creates a new Reliability instance
- `clone()`: Creates a copy of the factory

## Usage Example
```cpp
auto factory = ReliabilityFactory();
auto metric = factory.createEvaluation();
vector<float> deficits = {0.0, 0.1, -0.2, 0.0, 0.3};
float reliability = metric->calculate(deficits);
```