# Reservoir Class Documentation

## Overview
The Reservoir class represents a physical water reservoir system in the water resources management model. It handles complex water balance calculations, operational constraints, and various flow management scenarios.

## Core Functionality

### 1. Water Balance Management
- Storage calculations
- Pool elevation tracking
- Inflow/outflow balance
- Release and withdrawal handling
- Mass conservation options

### 2. Priority Handling

#### Operation Priorities (Highest to Lowest)
1. Minimum Pool Level Maintenance
   - Enforces minimum pool elevation constraints
   - Adjusts releases and withdrawals to maintain minimum pool
   - Takes precedence over minimum release requirements

2. Mass Conservation
   - When enabled (_conserve_mass = true):
     - Performs full water balance calculations
     - Accounts for all inflows/outflows
     - Uses average flows over timesteps
   - When disabled (_conserve_mass = false):
     - Uses simpler elevation-storage lookup
     - May sacrifice mass balance for operational goals

3. Release Management
   - Handles prescribed releases
   - Adjusts for physical constraints
   - Implements anti-oscillation controls

4. Withdrawal Management
   - Manages withdrawal requests
   - Handles ToComp transfers
   - Adjusts based on available water

### 3. Oscillation Prevention

The class implements several anti-oscillation mechanisms:

1. **Release Adjustment Algorithm**
```cpp
maxRelease = 2/timestep * (storage_change + avg_inflow - avg_withdrawal)
```

2. **Averaging Technique**
- Uses averaged flows over timesteps
- Implements gradual transitions
- Balances between target and current values

3. **Decision Logic**
```
if (maxRelease - decision > tolerance) {
    release = (maxRelease + (endInflow - withdraw - inToStore))/2
}
```

4. **State Protection**
- Tracks previous states
- Implements gradual state changes
- Prevents rapid oscillations

## Current Issues and Recommendations

### 1. Code Structure Issues

#### Problems:
- Long methods (finalizeSolution > 500 lines)
- Mixed responsibilities
- Inconsistent error handling
- Poor encapsulation

#### Recommendations:
1. Break down large methods:
```
finalizeSolution()
  ├── calculateWaterBalance()
  ├── enforceConstraints()
  ├── handleReleases()
  ├── handleWithdrawals()
  ├── updateTimeSeries()
  └── finalizeState()
```

2. Implement proper class hierarchy:
```
Reservoir
  ├── WaterBalanceManager
  ├── ConstraintHandler
  ├── StateManager
  └── TimeSeriesRecorder
```

### 2. Memory Management

#### Problems:
- Raw pointers for time series
- No clear ownership model
- Potential memory leaks

#### Recommendations:
1. Use smart pointers:
```cpp
std::unique_ptr<HourTS> _pool_ts;
std::shared_ptr<HourTS> _release_ts;
```

2. Implement RAII principles
3. Add proper destructor
4. Use std::optional for nullable values

### 3. Numeric Stability

#### Problems:
- Direct floating-point comparisons
- Magic numbers for tolerances
- No NaN/Inf protection

#### Recommendations:
1. Define proper comparison functions:
```cpp
bool isApproximatelyEqual(double a, double b, double tolerance = 1e-6);
bool isEffectivelyZero(double value, double tolerance = 1e-6);
```

2. Add value validation:
```cpp
void validateStorageValue(double storage);
void validateElevationValue(double elevation);
```

### 4. Error Handling

#### Problems:
- Inconsistent error reporting
- Mixed logging and business logic
- Poor error recovery

#### Recommendations:
1. Define error hierarchy:
```cpp
class ReservoirError : public std::runtime_error {};
class MinPoolViolation : public ReservoirError {};
class MassBalanceError : public ReservoirError {};
```

2. Implement consistent error handling:
```cpp
try {
    enforceMinimumPool();
} catch (const MinPoolViolation& e) {
    handleMinPoolViolation();
    notifyOperators();
}
```

## Potential Problems

### 1. Numerical Instability Risks
- Accumulation of floating-point errors
- Potential for divide-by-zero in calculations
- Unhandled edge cases in interpolation

### 2. Performance Issues
- Redundant calculations
- Unnecessary state copies
- Inefficient time series access

### 3. Thread Safety
- Shared state modifications
- No synchronization mechanisms
- Potential race conditions

### 4. Scalability Concerns
- Memory usage with large time series
- Performance with complex constraint sets
- State explosion with many parameters

## Implementation Recommendations

### 1. Modern C++ Features
```cpp
// Use std::optional for nullable values
std::optional<double> getRelease() const;

// Use strong types for units
using StorageVolume = StrongType<double, struct StorageTag>;
using FlowRate = StrongType<double, struct FlowTag>;

// Use enum class for states
enum class ReservoirState {
    Normal,
    MinPoolViolated,
    MaxPoolViolated,
    ReleaseLimited
};
```

### 2. Configuration Management
```cpp
struct ReservoirConfig {
    double minPool;
    double maxPool;
    bool conserveMass;
    double tolerances;
    // ... other configuration parameters
};
```

### 3. Logging and Monitoring
```cpp
class ReservoirLogger {
    void logStateChange(const ReservoirState& oldState, 
                       const ReservoirState& newState);
    void logConstraintViolation(const ConstraintViolation& violation);
    void logMassBalanceError(const MassBalanceError& error);
};
```

### 4. Testing Infrastructure
```cpp
class ReservoirTest {
    void testMassConservation();
    void testMinPoolConstraint();
    void testOscillationPrevention();
    void testStateTransitions();
};
```

## Best Practices for Usage

### 1. Initialization
```cpp
Reservoir reservoir(config);
reservoir.setInitialConditions(initialStorage, initialPool);
reservoir.validateConfiguration();
```

### 2. Operation
```cpp
// Regular timestep operation
reservoir.beginTimestep(currentDate);
reservoir.processInflows(inflows);
reservoir.calculateReleases();
reservoir.finalizeTimestep();

// Error handling
try {
    reservoir.enforceConstraints();
} catch (const ConstraintViolation& e) {
    handleViolation(e);
}
```

### 3. Monitoring
```cpp
// State monitoring
reservoir.getStateReport();
reservoir.checkMassBalance();
reservoir.validateConstraints();

// Performance monitoring
reservoir.getPerformanceMetrics();
```

## Future Improvements

1. **Real-time Operation Support**
   - Better handling of real-time data
   - Improved state estimation
   - Faster constraint resolution

2. **Advanced Features**
   - Uncertainty handling
   - Forecast integration
   - Optimization capabilities

3. **Integration Capabilities**
   - Better interfacing with other components
   - Standardized data exchange
   - Improved external system connectivity