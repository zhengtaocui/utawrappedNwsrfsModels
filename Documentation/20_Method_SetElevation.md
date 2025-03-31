# SetElevation Class Documentation

## Overview
The SetElevation class is a specialized reservoir operation method that manages and controls reservoir water surface elevations. It is derived from the ReservoirMethod class and is designed to adjust reservoir releases to meet target elevation levels while handling both prescribed elevation targets and observed elevation data.

## Key Features

### 1. Elevation Control
- Manages reservoir elevation by calculating required releases to meet target elevations
- Supports both observed elevation data and target elevation values
- Can interpolate between elevation targets
- Ensures minimum release requirements are met
- Includes anti-oscillation mechanisms for stable operations

### 2. Blending Operations
The class supports two types of blending operations:
- **BLENDTS**: For blending with observed time series data
- **BLENDTBL**: For blending table-based elevation targets
- Both types support gradual transitions between different target elevations

### 3. Key Components
- `_elev_ctl`: Controls target elevation values
- `_pool_obs`: Stores observed pool/elevation data
- `_n_blend_tbl`: Number of time steps for table-based blending
- `_n_blend_ts`: Number of time steps for time series blending
- `_tbl_step`: Tracks the progress of table-based blending
- `_ts_step`: Tracks the progress of time series blending

## Main Operations

### Construction and Initialization
- `SetElevation(Reservoir* owner)`: Constructor
- `initialize()`: Initializes instance data members
- `construct()`: Reads configuration data and sets up the method

### Core Algorithm
The `solveMethod()` function implements the main algorithm:
1. Calculates required releases to meet elevation targets
2. Handles blending between different elevation targets
3. Ensures minimum release requirements are met
4. Implements anti-oscillation mechanisms
5. Manages water balance calculations

### State Management
- `setInactiveState()`: Manages inactive state of the method
- `setCOstring()`: Handles carryover data between time steps

## Configuration Parameters

### Required Parameters
- `VALUES`: Elevation target values
- `INTERPOLATE`: (Optional) Enables interpolation between target values

### Blending Parameters
- `BLENDTBL` or `BLEND`: For table-based blending
  - Number of timesteps for blending
  - Current step in the blending process
- `BLENDTS`: For time series blending
  - Number of timesteps for blending
  - Current step in the blending process

### Time Series Input
- `TSINPUT OBSERVEDPOOL`: For observed pool elevation data

## Usage Example
```
VALUES
01JAN2025 1000.0
01FEB2025 1005.0
01MAR2025 1010.0
ENDVALUES
INTERPOLATE
BLENDTBL 5
BLENDTS 3
TSINPUT OBSERVEDPOOL obs.pool.ts
```

## Best Practices
1. Always specify target elevations in the VALUES section
2. Use blending when smooth transitions between targets are needed
3. Configure anti-oscillation parameters appropriately
4. Monitor minimum release requirements
5. Validate water balance calculations

## Error Handling
- Validates input parameters
- Checks for missing or invalid elevation data
- Ensures minimum pool requirements are met
- Handles interpolation and blending edge cases

## Performance Considerations
- Implements efficient water balance calculations
- Uses anti-oscillation mechanisms to prevent operational instability
- Optimizes blending calculations for smooth transitions

## Priority Handling
The SetElevation method must work within the reservoir's physical constraints:

### Minimum Release Handling
When target elevation cannot be achieved while maintaining minimum release:
- Release is set to minimum required value
- Warning message generated about inability to meet target
- May take multiple timesteps to reach target elevation

### Oscillation Prevention
To prevent oscillations when adjusting releases:
```
if (preRelease != (inflow - withdraw) - inToStore) {
    release = (preRelease + inflow - withdraw - inToStore) / 2
}
```
- Uses semi-implicit solution for stability
- Averages release with available water
- Special handling for filling patterns

### Constraint Resolution
1. Calculates required release for target elevation
2. Validates against minimum release requirements
3. Applies anti-oscillation if needed
4. Falls back to minimum release if target cannot be met

For more details on how SetElevation interacts with other operation methods, see operation_priorities.md.