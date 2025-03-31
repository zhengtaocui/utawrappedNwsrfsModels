# Reservoir Operation Method Priorities

## Overview
This document details how conflicts are resolved between different reservoir operation methods (SetRelease, SetElevation, and SetWithdrawal) when they attempt to control the same reservoir.

## Priority Order
The system implements a strict priority order when handling conflicts:

1. **Minimum Pool Elevation** (Highest Priority)
   - Always enforced first
   - Will reduce releases and withdrawals if needed to maintain minimum pool
   - Implemented in Reservoir::finalizeSolution
   - Cannot be overridden by any other operational rules

2. **Release Requirements** (Second Priority)
   - Enforced after minimum pool requirements
   - Will be reduced only if needed to maintain minimum pool
   - Uses anti-oscillation algorithms to smooth transitions
   - May be set to 0.0 if necessary to maintain minimum pool

3. **Withdrawal Requirements** (Lowest Priority)
   - Only adjusted if both minimum pool maintenance and release requirements cannot be met
   - Reduced last after releases have been reduced to 0.0
   - Calculations consider remaining available water after other priorities

## Conflict Resolution Process

### When Pool Falls Below Minimum:
1. System forces pool level to minimum (_pool = _min_pool)
2. Recalculates maximum possible release to maintain minimum pool
3. If necessary, reduces release using anti-oscillation algorithm:
   ```
   release = (maxRelease + inflow - withdraw - inToStore) / 2
   ```
4. If release must be reduced to 0.0, then calculates maximum withdrawal:
   ```
   maxWithdrawal = 2/timestep * (storage_change + avg_inflow - avg_release) - start_withdraw
   ```

### Anti-oscillation Handling
1. For releases:
   - Uses averaging with available inflow when release needs reduction
   - Prevents sudden changes in release values
   - Smooths transitions between different operational states

2. For withdrawals:
   - Implements anti-oscillation when withdrawal reduction needed
   - Uses averaging between maxWithdrawal and inflow
   - Prevents operational instability

## Error and Warning Handling

The system generates warnings when:
1. Release targets cannot be met due to minimum pool constraints
2. Withdrawal targets need reduction
3. Water balance violations occur due to minimum pool enforcement

## Example Scenario
```
Initial Conditions:
- Pool below minimum target
- SetRelease target: 100 cfs
- SetWithdrawal target: 50 cfs

Resolution Steps:
1. Force pool to minimum level
2. Calculate max possible release
3. If max release < 100 cfs, reduce release with anti-oscillation
4. If release must be 0, reduce withdrawal as needed
```

## Implementation Details

### SetElevation Method
- Uses semi-implicit solution considering:
  - Current and previous inflows
  - Current withdrawals
  - Storage changes needed
- Implements sophisticated anti-oscillation algorithm

### SetRelease Method
- Directly sets target release values
- Must respect minimum pool constraints
- Uses simpler anti-oscillation when reducing releases

### Combined Operations
- All methods validate against minimum pool requirements
- Finalization step in Reservoir class enforces priorities
- Water balance maintained through averaging of flows over timestep

## Best Practices
1. Configure minimum pool levels appropriately
2. Use blending parameters to smooth transitions
3. Monitor water balance when multiple constraints are active
4. Consider anti-oscillation parameters in operation rules
5. Validate priority handling during model setup

## Pump Transfer Interactions

When a WaterPump transfers water between reservoirs, it interacts with the priority system in both source and destination reservoirs:

### Source Reservoir
1. Pump withdrawals are treated as standard withdrawals in the priority system
2. Must respect minimum pool requirements
3. Cannot interfere with required releases
4. May be reduced or stopped if insufficient water is available
5. Uses special tie connections for withdrawal tracking

### Destination Reservoir
1. Pumped inflows are added to the destination's inflow through special tie series
2. Inflows participate in normal water balance calculations
3. May affect destination reservoir's ability to meet its release targets
4. Can help maintain minimum pool requirements

### Priority Resolution Process
When multiple operation methods affect the same reservoirs:

1. Source Reservoir:
   - First enforces minimum pool
   - Then ensures required releases
   - Finally allows pump withdrawal if water is available

2. Destination Reservoir:
   - Receives pumped water as inflow
   - Processes inflow through normal priority system
   - May use additional water for:
     - Maintaining minimum pool
     - Meeting release requirements
     - Satisfying other withdrawals