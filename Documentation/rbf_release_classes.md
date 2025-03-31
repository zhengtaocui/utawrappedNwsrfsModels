# SetRbfRelease and SetFiroRbfRelease Classes Documentation

## Overview

The SetRbfRelease and SetFiroRbfRelease classes implement reservoir release methods using Radial Basis Function (RBF) approaches. Both classes inherit from ReservoirMethod and provide mechanisms for calculating reservoir releases based on current conditions.

## Key Design Principles

1. Uses beginning-of-timestep elevation (`_prevPool`) for operational decisions
2. Bases release calculations on normalized current system state
3. Enforces minimum release constraints
4. Provides smooth transitions between different release regimes

## SetRbfRelease Class

### Purpose
Implements a basic RBF-based release calculation that considers:
- Current reservoir elevation (from beginning-of-timestep)
- Time of year (month)
- Minimum release requirements 
- RBF parameters for release calculation

### Key Components

#### Attributes
- `_prevPool`: double - Beginning-of-timestep pool elevation (from Reservoir)
- `_initialVolume`: double - Initial reservoir volume
- `_Rmin`: double - Minimum release requirement
- `_table`: vector<RBFParams> - Table of RBF parameters
- `_tableConv`: double - Unit conversion factor for table values
- `_isCopy`: int - Tracks if instance is a copy
- `_Active`: int - Method activation state

#### RBFParams Structure
```cpp
struct RBFParams {
    double R;    // Maximum release
    double t0;   // Time center (month)
    double tr;   // Time spread
    double l0;   // Level center (elevation)
    double lr;   // Level spread
}
```

### Core Methods

1. **RBFRelease Calculation**
```cpp
double RBFRelease(double elev, double month)
```
- Uses Gaussian functions to blend releases based on:
  - Current elevation vs target elevation
  - Current month vs target month
  - Maximum release values
- Provides smooth transitions between different release regimes

2. **State Management** 
- `setInactiveState()`: Resets operational state
- `setCOstring()`: Manages carryover parameters
- `transferCO()`: Handles state transfer between runs

## SetFiroRbfRelease Class 

### Purpose
Extends SetRbfRelease with Forecast-Informed Reservoir Operations (FIRO) capabilities by incorporating:
- Forecast data
- Multiple operation modes based on conditions
- Enhanced parameter set for different scenarios

### Key Components

#### FiroRBFParams Structure
```cpp
struct FiroRBFParams {
    double R;     // Maximum release
    // Drought condition parameters
    double t00;   // Time center 
    double tr0;   // Time spread
    double l00;   // Level center
    double lr0;   // Level spread
    // Normal condition parameters 
    double t01;   // Time center
    double tr1;   // Time spread  
    double l01;   // Level center
    double lr1;   // Level spread
    // Flood condition parameters
    double t02;   // Time center
    double tr2;   // Time spread
    double l02;   // Level center
    double lr2;   // Level spread
}
```

### Core Methods

1. **FiroRBFRelease Calculation**
```cpp
double FiroRBFRelease(double elev, double month, double forecast_diff)
```
- Enhances basic RBF release with:
  - Forecast information integration
  - Condition-based parameter selection
  - Multiple operational modes (drought/normal/flood)

2. **Operational Modes**
The release calculation switches between three modes based on forecast conditions:
- Drought Mode: Uses parameters set (t00, tr0, l00, lr0)
- Normal Mode: Uses parameters set (t01, tr1, l01, lr1) 
- Flood Mode: Uses parameters set (t02, tr2, l02, lr2)

## Implementation Notes

### State Management
Both classes maintain:
- Current operational state
- Carryover parameters between runs 
- Unit conversion handling
- Initialization parameters

### Error Handling
- Input validation for parameters
- Minimum release enforcement
- Missing value handling
- Unit conversion safety

### Performance Considerations
- Gaussian function calculations
- Parameter blending operations
- State transfer efficiency

## Usage Example

```cpp
// Basic RBF Release
SetRbfRelease* rbf = new SetRbfRelease(reservoir);
rbf->construct(params, n_params);
double release = rbf->RBFRelease(normalized_elevation, normalized_month);

// FIRO-enhanced Release  
SetFiroRbfRelease* firo = new SetFiroRbfRelease(reservoir);
firo->construct(params, n_params);
double release = firo->FiroRBFRelease(normalized_elevation, normalized_month, forecast_diff);
```

## Integration Notes

1. Both classes integrate with the broader reservoir system through:
   - ReservoirMethod base class
   - Time series management
   - State persistence
   - Parameter management

2. Key differences:
   - SetRbfRelease: Basic RBF implementation
   - SetFiroRbfRelease: Enhanced with forecast integration
   - Parameter structure complexity
   - Operational mode handling

3. Common Features:
   - Gaussian blending
   - Minimum release enforcement
   - State management
   - Parameter validation