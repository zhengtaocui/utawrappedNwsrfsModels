# Priority Order in Reservoir Operations

When multiple operational methods (SetWithdraw, SetElevation, and SetRelease) are enacted together on a reservoir, the system follows a strict priority order to resolve conflicts. This document outlines this priority hierarchy.

## 1. Minimum Release Requirements (Highest Priority)

The system gives highest priority to maintaining minimum release requirements:

- Minimum release values must always be satisfied regardless of other operational targets
- If any operation would cause release to go below minimum, the release is set to the minimum release value 
- This is enforced in both SetRelease and SetElevation methods
- Code implementation ensures this through preRelease checks and adjustments in SetElevation and SetRelease solveMethod()

## 2. Pool Elevation Targets (Second Priority)

Pool elevation targets are considered next in priority:

- SetElevation attempts to meet target elevations while respecting minimum release constraints
- Uses sophisticated anti-oscillation mechanisms to maintain stable operations
- If target elevation cannot be achieved while maintaining minimum release, the elevation target is compromised
- The method incorporates blending mechanisms to smooth transitions between different target elevations

## 3. Withdrawal Operations (Lowest Priority)

Withdrawal operations have the lowest priority:

- Withdrawals are adjusted or reduced if they conflict with higher priority operations
- Checked last in the reservoir mass balance calculations
- Will be reduced if there's insufficient storage to maintain minimum pool levels
- Withdrawal reductions occur in Reservoir::finalizeSolution() when necessary

## Implementation Details

The priority order is implemented through several mechanisms:

1. **Checks and Balances**
   - finalizeSolution() method performs final validation and adjustments
   - Anti-oscillation logic prevents unstable operations when methods conflict
   - Mass balance calculations ensure physical constraints are respected

2. **Method Coordination**
   - Each method is aware of constraints from higher priority operations
   - Methods coordinate through the reservoir's state variables
   - Blending mechanisms in each method help smooth transitions

3. **Conflict Resolution**
   - If conflicts arise, lower priority operations are adjusted
   - System maintains minimum release requirements even if it means compromising other targets
   - Withdrawals are reduced as needed to maintain higher priority operations

## Code References

Key implementation locations:

- Reservoir::finalizeSolution() - Final validation and conflict resolution
- SetElevation::solveMethod() - Pool elevation targeting with minimum release respect
- SetRelease::solveMethod() - Release calculations and minimum release enforcement
- SetWithdraw::solveMethod() - Withdrawal calculations with consideration of constraints

## Design Rationale

This priority order ensures:

1. Dam safety through guaranteed minimum releases
2. Operational stability through managed pool levels
3. Water supply needs are met when resources allow
4. Smooth transitions between operational states
5. Physical constraints are always respected

The system is designed to degrade gracefully - when resources are constrained, it maintains critical operations (minimum releases) while reducing less critical ones (withdrawals) as needed.