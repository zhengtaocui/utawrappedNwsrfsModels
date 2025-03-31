# Sub-timestep Calculations Enhancement Documentation

## Overview
This enhancement improves the accuracy of reservoir calculations by implementing sub-timestep calculations within the main simulation timestep. The approach divides each main timestep into smaller intervals for more precise water balance calculations while maintaining compatibility with existing input/output interfaces.

## Technical Details

### 1. Core Concept
- Divide main timestep (e.g., 6 hours) into smaller sub-intervals (e.g., 1 hour)
- Perform water balance calculations at sub-timestep level
- Maintain mass conservation across sub-timesteps
- Return to main timestep resolution for external interfaces

### 2. Implementation Components

#### A. Configuration
```cpp
struct SubTimestepConfig {
    int numIntervals;      // Number of sub-intervals per timestep
    double intervalLength; // Length of each sub-interval in seconds
    bool enabled;         // Whether sub-timestep calculations are enabled
};
```

#### B. Water Balance Calculation
For each sub-timestep i:
```cpp
storage[i] = storage[i-1] + 
    (inflow[i] * subTimeStep) -
    (release[i] * subTimeStep) - 
    (withdrawal[i] * subTimeStep)
```

#### C. Flow Interpolation
Linear interpolation between timesteps:
```cpp
flow[i] = startFlow + (endFlow - startFlow) * (i / numIntervals)
```

### 3. Key Benefits
1. Improved Accuracy:
   - Better handling of non-linear processes
   - More precise tracking of rapid flow changes
   - Reduced numerical errors

2. Enhanced Stability:
   - Smoother transitions between states
   - Better convergence in iterative calculations
   - Reduced oscillation potential

3. Backward Compatibility:
   - No changes to external interfaces
   - Maintains existing time series structure
   - Compatible with current state management

### 4. Implementation Details

#### Modified Components
1. Reservoir Class:
   - Added sub-timestep configuration
   - Enhanced finalizeSolution method
   - Added interpolation utilities

2. Water Balance:
   - Sub-interval calculations
   - Mass conservation checks
   - State tracking improvements

#### Performance Considerations
1. Computational Impact:
   - Linear increase with number of sub-timesteps
   - Minimal memory overhead
   - Configurable precision/performance tradeoff

2. Numerical Stability:
   - CFL-like condition for sub-timestep size
   - Interpolation method selection
   - Error accumulation management

### 5. Usage

#### Configuration
```cpp
// Example configuration
_subTimestep.numIntervals = 6;  // For hourly sub-steps in 6-hour timestep
_subTimestep.enabled = true;    // Enable sub-timestep calculations
```

#### Execution Flow
1. Initialize sub-timestep parameters
2. For each main timestep:
   - Calculate sub-interval flows
   - Perform water balance at sub-timestep level
   - Aggregate results to main timestep
3. Update state variables and continue

### 6. Limitations and Considerations
- Increased computational overhead
- Need for careful parameter selection
- Potential for numerical artifacts at sub-timestep boundaries
- Memory usage scales with number of sub-intervals

### 7. Future Enhancements
1. Adaptive sub-timestep sizing
2. Higher-order interpolation methods
3. Parallel computation of sub-intervals
4. Dynamic stability criteria

## Implementation Requirements
1. Add sub-timestep configuration structure
2. Modify water balance calculations
3. Implement interpolation methods
4. Add validation checks
5. Update state management
6. Add performance monitoring