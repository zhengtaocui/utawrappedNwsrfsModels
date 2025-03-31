# Guide for Optimizing Joint Reservoir Operations

## Overview
This guide explains how to modify the reservoir system model to remove dependencies on observed data, enabling optimization of joint operation rules. The model will use initial conditions from statesI.txt and inflow data from ts.txt.

## Required Modifications

### 1. Parameter File Changes

#### Remove Observed Data Dependencies
For each reservoir (PCT, BLN, STI, GGL, GNG), remove or comment out:
```
ADJUST [reservoir] SET_TO_OBS
  TSINPUT OBSERVEDPOOL [reservoir]_POOL
  TSINPUT OBSERVEDRELEASE [reservoir]_RELEASE
  ADJSIM OFF
```

#### Modify Input Sources
1. **Inflow Specifications**:
   ```
   TIMESERIES
     # Replace observed inflow inputs with ts.txt references
     INPUT [reservoir]INF RQIN 6 [reservoir]_INFLOW   # From ts.txt
   ```

2. **Initial Conditions**:
   - Remove explicit INITIALPOOL/PREVIOUSPOOL settings
   - These will be read from statesI.txt

### 2. Critical Parameters to Preserve

#### Flow Routing Parameters
```
LAGK Parameters:
- PCT_TO_HML (HMLT2_LAGK)
- HML_TO_GAS (GAST2_LAGK)
- GAS_TO_BLN (BLNT2_LAGK)
- GGL_TO_GNG (GNGT2_LAGK)
```

#### Storage Constraints
```
For each reservoir:
- Minimum pool elevation
- Maximum storage capacity
- Flood control storage zones
- Spillway characteristics
```

## Operation Rule Modifications

### 1. Release Decision Hierarchy

#### Primary Controls
1. **Minimum Pool Protection**:
   - Maintain as highest priority
   - Use lookup tables based on storage state

2. **Flood Control**:
   ```
   SETMIN [reservoir] CAPACITIES
     LOOKUP3 [reservoir] NORMAL
     LOOKUP3 [reservoir] CAPACITY
   ```

3. **System Coordination**:
   ```
   # Index-based operations
   LOOKUP3 [reservoir]_INDEX    [reservoir]_INDEX
     ROWVAR [reservoir]_PERCENTF.ENDINGDISCHARGE
     COLUMNVAR SYS_PERCENTF.ENDINGDISCHARGE
   ```

### 2. Optimization Variables

#### Key Decision Variables
1. **Release Rules Parameters**:
   - Normal operation thresholds
   - Capacity allocation percentages
   - Index-based release rates

2. **Storage Zone Boundaries**:
   - Conservation pool levels
   - Flood control triggers
   - Emergency storage limits

3. **Coordination Parameters**:
   - Inter-reservoir balance targets
   - System-wide storage distribution
   - Channel capacity allocation

## Implementation Steps

### 1. Initial Setup
1. Create statesI.txt with:
   - Initial pool elevations
   - Initial releases
   - Initial storage values
   - Previous state information

2. Prepare ts.txt with:
   - Inflow time series
   - Local flow contributions
   - Meteorological data (rainfall, evaporation)

### 2. Model Structure Updates

#### Remove Observation Dependencies
```
1. Comment out all ADJUST blocks
2. Remove OBSERVEDPOOL references
3. Remove OBSERVEDRELEASE references
4. Update TSINPUT sources to ts.txt
```

#### Modify Rules Section
```
RULES
  [TRUE]
    ::LOOKUP3      [reservoir] NORMAL
  [TRUE]
    ::SETMIN       [reservoir] CAPACITIES
  [TRUE]
    ::LOOKUP3      [reservoir]_INDEX [reservoir]_INDEX
```

### 3. Operating Thresholds

#### Conservation Pool Operations
```
LOOKUP3 [reservoir] NORMAL
  ROWVAR [reservoir].STARTINGPOOL
  COLUMNVAR [reservoir]_INDEX.STARTINGDISCHARGE
  # Optimization variables:
  VALUES
    [elevation] [release1] [release2] [release3]
```

#### Flood Control Operations
```
LOOKUP3 [reservoir] CAPACITY
  ROWVAR [reservoir].STARTINGPOOL
  COLUMNVAR [Local_Flow].STARTINGDISCHARGE
  # Optimization variables:
  VALUES
    [elevation] [maxRelease1] [maxRelease2]
```

## Optimization Considerations

### 1. Objective Functions
- Minimize flood damages
- Maximize water supply reliability
- Balance system storage
- Maintain environmental flows

### 2. Constraints
```
Physical Constraints:
- Minimum pool elevations
- Maximum release rates
- Channel capacities
- Storage limits

Operational Constraints:
- Rate of change limits
- Minimum environmental flows
- Water supply requirements
```

### 3. Performance Metrics
1. **Reliability Metrics**:
   - Water supply shortage frequency
   - Flood control performance
   - Environmental flow compliance

2. **System Metrics**:
   - Storage balance index
   - Release efficiency
   - Coordination effectiveness

## File Structure Requirements

### 1. statesI.txt Format
```
[reservoir_name]
INITIALPOOL [elevation]
PREVIOUSPOOL [elevation]
INITIALRELEASE [flow]
PREVIOUSRELEASE [flow]
INITIALWITHDRAW [flow]
INITIALINFLOW [flow]
PREVIOUSWITHDRAW [flow]
PREVIOUSINFLOW [flow]
```

### 2. ts.txt Format
```
[timestamp] [reservoir1_inflow] [reservoir2_inflow] ... [local_flow1] [local_flow2] ...
```

## Recommended Operating Sequence

1. **System State Assessment**:
   - Read initial conditions
   - Process inflow forecasts
   - Calculate storage indices

2. **Release Decisions**:
   - Evaluate minimum pool constraints
   - Calculate flood control needs
   - Determine coordinated releases

3. **System Updates**:
   - Route releases through system
   - Update storage states
   - Calculate performance metrics

4. **Optimization Feedback**:
   - Evaluate objective functions
   - Update decision variables
   - Check convergence criteria