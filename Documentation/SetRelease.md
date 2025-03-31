# SetRelease Class Documentation

## Overview
The SetRelease class is a specialized reservoir operation method that manages release operations based on pool elevation levels and target release schedules. It inherits from ReservoirMethod and provides sophisticated controls for reservoir releases with support for interpolation, blending, and observed data integration.

## Key Features

### 1. Release Control Methods
- Manages releases based on pool elevation levels
- Supports multiple interpolation modes:
  - `INTERPOLATE_TIME`: Interpolates between time steps
  - `INTERPOLATE_ELEV`: Interpolates between elevation levels
  - `INTERPOLATE_ALL`: Interpolates across both time and elevation
- Handles both scheduled and observed releases
- Supports weekly variation patterns

### 2. Blending Operations
- **BLENDTS**: Blends between time series data points
- **BLENDTBL**: Blends between table-based values
- Provides smooth transitions between different release targets
- Configurable number of blending steps

### 3. Key Components
- `_release_ctl`: Array of DistributedTS objects for release control
- `_release_obs`: Optional observed release time series
- `_elev`: Array of elevation values corresponding to release schedules
- `_inWeekScalars`: Optional weekly variation patterns
- Blending control parameters:
  - `_n_blend_tbl`: Number of table blending steps
  - `_n_blend_ts`: Number of time series blending steps
  - `_tbl_step`: Current table blending step
  - `_ts_step`: Current time series blending step

## Main Operations

### Construction and Initialization
```
SetRelease(Reservoir* owner)
```
- Initializes a new SetRelease method
- Sets up release control arrays and time series
- Establishes blending parameters

### Core Algorithm (solveMethod)
The `solveMethod` function implements the main release calculation logic:
1. Checks for observed release values
2. Determines appropriate elevation-based release targets
3. Applies interpolation based on configured mode
4. Handles blending if active
5. Ensures minimum release requirements are met

### State Management
- `setInactiveState()`: Resets blending states and deactivates method
- `setCOstring()`: Manages carryover data between time steps

## Configuration Parameters

### Required Parameters
- `VALUES`: Release target values at different elevations
- `ELEV`: List of elevation points for release control

### Optional Parameters
- `INTERPOLATE`: Configures interpolation mode
  - TIME: Interpolate between timesteps
  - ELEV: Interpolate between elevations
  - ALL/BOTH: Interpolate across both
- `BLENDTBL`/`BLENDTS`: Number of steps for blending
- `WEEKLYVARIATION`: Weekly release pattern scalars
- `TSINPUT OBSERVEDRELEASE`: For observed release data

## Usage Example
```
SETRELEASE MAINREL
VALUES
ELEV 1000.0 1010.0 1020.0 ENDELEV
01JAN2025 100.0 150.0 200.0
01FEB2025 120.0 170.0 220.0
ENDVALUES
INTERPOLATE ALL
BLENDTBL 5
WEEKLYVARIATION 1.0 0.9 1.1 1.0 0.9 1.0 1.1
```

## Best Practices
1. Define sufficient elevation points for good release control
2. Use blending for smooth transitions between targets
3. Consider weekly variations for operational patterns
4. Configure interpolation based on operational needs
5. Use observed release data when available for improved control

## Error Handling
- Validates elevation order in release tables
- Ensures minimum release requirements
- Handles missing or invalid release values
- Manages interpolation boundary conditions

## Performance Considerations
- Implements efficient release calculations
- Uses anti-oscillation mechanisms for stable operations
- Optimizes blending calculations for smooth transitions

## Priority Handling
The SetRelease method implements specific priority handling behaviors:

### Minimum Pool Interaction
- Must respect minimum pool constraints even when they conflict with release targets
- Release targets are automatically reduced if they would violate minimum pool
- Uses anti-oscillation algorithm when reducing releases:
```
if (maxRelease != (inflow - withdraw)) {
    release = (maxRelease + inflow - withdraw) / 2
}
```

### Release Target Achievement
When conflicts occur:
1. Minimum pool requirements take precedence
2. Release targets are reduced if needed
3. Anti-oscillation is applied to smooth transitions
4. Warning messages indicate when targets cannot be met

For detailed information about how SetRelease interacts with SetElevation and SetWithdrawal methods, see operation_priorities.md.