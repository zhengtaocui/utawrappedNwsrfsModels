# Adjust Class Documentation

## Overview

The Adjust class is a reservoir operation method that adjusts simulated reservoir states (pool elevation and release) to match observed data when available. It serves as a mechanism to incorporate real-world observations into the reservoir simulation, helping to keep the model aligned with actual conditions.

## Purpose

1. Blend simulated reservoir operations with observed data
2. Support model state correction using real-world measurements
3. Allow for gradual transitions between simulated and observed values
4. Provide flexibility in how strictly the model follows observations

## Key Components

### Attributes

- `_pool_obs`: HourTS* - Observed pool elevation time series
- `_release_obs`: HourTS* - Observed release time series
- `_n_blend`: int - Number of timesteps over which to blend between simulated and observed values
- `_n_tstep`: int - Current timestep in blending sequence
- `_adjsim`: int - Flag controlling whether adjustments are active (1) or inactive (0)
- `_last_obs`: TSDate - Last date when observed data was available
- `_last_obs_rel`: double - Last observed release value
- `_deviate`: double - Difference between simulated and observed values used in blending

### Operation Modes

The Adjust method has three main operation modes based on available observed data:

1. **Pool and Release Observations (Option A)**
   - Adjusts both pool elevation and release to match observations
   - Uses blending when transitioning between observed values

2. **Pool Observations Only (Option B)**
   - Adjusts pool elevation to match observations
   - Release remains as calculated by other methods
   - Mass balance checks are disabled when setting observed pool

3. **Release Observations Only (Option C)**
   - Adjusts release to match observations
   - Pool elevation is calculated through mass balance
   - Supports blending for smooth transitions

### Key Methods

1. **Construction and Setup**
```cpp
Adjust(Reservoir* owner);  // Constructor
int construct(char** re_list, int n_items);  // Reads configuration
```

2. **Core Operations**
```cpp
int solveMethod(TSDate& cur_date, int isPrimarySolution, double** group_val);
void setInactiveState();  // Reset blending state
```

3. **State Management**
```cpp
int setCOstring();  // Manages carryover parameters
int setCOstring_AdjsimOff(TSDate& cur_date);  // Special carryover handling
```

## Configuration Options

### Input Parameters

1. **TSINPUT**
   - `OBSERVEDPOOL` - Time series of observed pool elevations
   - `OBSERVEDRELEASE` - Time series of observed releases

2. **BLEND/BLENDTS** 
   - Number of timesteps for blending
   - Current step in blend sequence
   - Controls smoothness of transitions

3. **ADJSIM**
   - `ON` (default) - Adjustments are active
   - `OFF` - Disables adjustments but maintains observation recording

### Example Configuration
```
ADJUST AdjustMethod1
  TSINPUT OBSERVEDPOOL PoolTS.1HOUR
  TSINPUT OBSERVEDRELEASE ReleaseTS.1HOUR
  BLENDTS 5  # 5-step blending
  ADJSIM ON
END
```

## Implementation Notes

### State Management
- Maintains carryover parameters between runs
- Tracks blending status and progress
- Records last known observed values

### Error Handling
- Validates minimum release constraints
- Handles missing observed values
- Provides warning messages for configuration issues

### Performance Considerations
- Minimal computational overhead
- Efficient blending calculations
- State persistence handling

## Usage Guidelines

1. **When to Use**
   - Need to incorporate real-world observations
   - Want to maintain model alignment with actual conditions
   - Need smooth transitions between simulated and observed operations

2. **Best Practices**
   - Configure appropriate blending periods
   - Validate observed data quality
   - Consider using ADJSIM OFF for verification runs

3. **Limitations**
   - Requires quality observed data
   - May affect mass balance when using observed pools
   - Cannot extrapolate beyond available observations

## Integration

### With Other Methods
- Works alongside other reservoir operation methods
- Can be part of method combinations
- Respects minimum release constraints

### Within System
- Integrates with reservoir state management
- Supports time series management
- Maintains state persistence through carryover

## Example Usage

```cpp
// Create and configure Adjust method
Adjust* adjust = new Adjust(reservoir);
adjust->construct(config_params, n_params);

// During simulation
adjust->solveMethod(current_date, isPrimary, NULL);

// Check if adjustments are active
if(adjust->adjsim()) {
    // Handle adjusted states
}
```