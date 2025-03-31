# WaterPump Water Balance Implementation

## Overview

The WaterPump class implements a comprehensive water balance mechanism to ensure that water is properly accounted for as it moves between components in the model. This document explains how water balance is maintained between the source and destination components connected to a WaterPump.

## Water Balance Mechanism

The water balance mechanism in the WaterPump class consists of several key components:

1. **Special Tie Time Series**:
   - `_source_withdraw_ts`: Tracks water withdrawn from the source component
   - `_dest_inflow_ts`: Tracks water delivered to the destination component

2. **Connection Setup**:
   - The `setupWaterBalanceConnections()` method establishes the connections between the pump and its source/destination components
   - This method is called after all components are created and linked in the model topology

3. **Water Balance Updates**:
   - The `updateWaterBalance(TSDate&)` method is called during each simulation time step
   - This method updates the water balance in the source and destination components based on the current flow rate

## Implementation Details

### Special Tie Time Series

The WaterPump class uses two special time series to track water movement:

```cpp
// Special tie time series for water balance
HourTS _source_withdraw_ts;  // Time series for water withdrawn from source
HourTS _dest_inflow_ts;      // Time series for water delivered to destination
```

These time series are initialized in the `setupWaterBalanceConnections()` method and updated in the `updateWaterBalance(TSDate&)` method.

### Water Balance Setup

The `setupWaterBalanceConnections()` method sets up the special tie connections:

```cpp
int WaterPump::setupWaterBalanceConnections() {
    // Initialize time series for source withdrawal and destination inflow
    _source_withdraw_ts.setDate1(Method::getForecastDate1());
    _source_withdraw_ts.setDate2(Method::getForecastDate2());
    _source_withdraw_ts.setDataInterval(Method::getTimeInterval(), Method::getTimeMult());
    _source_withdraw_ts.allocateDataSpace();
    
    _dest_inflow_ts.setDate1(Method::getForecastDate1());
    _dest_inflow_ts.setDate2(Method::getForecastDate2());
    _dest_inflow_ts.setDataInterval(Method::getTimeInterval(), Method::getTimeMult());
    _dest_inflow_ts.allocateDataSpace();
    
    // Set up identifiers for the time series
    _source_withdraw_ts.setDescription("WaterPump withdrawal from source");
    _dest_inflow_ts.setDescription("WaterPump delivery to destination");
    
    // Connect the destination inflow time series to the destination component
    _destination->setInflowTS(&_dest_inflow_ts);
    
    return STATUS_SUCCESS;
}
```

### Water Balance Updates

The `updateWaterBalance(TSDate&)` method updates the water balance in the source and destination components:

```cpp
void WaterPump::updateWaterBalance(TSDate& date) {
    // Set the flow values in the time series
    _source_withdraw_ts.setDataValue(date, flowRate);
    _dest_inflow_ts.setDataValue(date, flowRate);
    
    // Update the source component based on its type
    if (_sourceType == 1) { // Reservoir
        Reservoir* res = static_cast<Reservoir*>(_source);
        // Add to the withdrawal
        if (res->_withdraw == MISSING) {
            res->_withdraw = flowRate;
        } else {
            res->_withdraw += flowRate;
        }
    } else { // Node
        Node* node = static_cast<Node*>(_source);
        // Add to the diversion
        node->_diversion += flowRate;
    }
    
    // The destination inflow is handled automatically through the time series connection
}
```

## Integration with Simulation

The water balance mechanism is integrated into the simulation process through the `solveMethod` function:

```cpp
int WaterPump::solveMethod(TSDate& cur_date, int isPrimarySolution, double** group_val) {
    // ... (other code)
    
    // Calculate flow rate based on current parameters
    flowRate = calculateFlowRate(heightDifference, powerInput);
    
    // ... (other code)
    
    // Update water balance in source and destination components
    updateWaterBalance(cur_date);
    
    // ... (other code)
    
    return STATUS_SUCCESS;
}
```

## Water Balance Accounting

The water balance accounting follows these principles:

1. **Source Component**:
   - For Reservoir sources, the water is added to the reservoir's withdrawal (`_withdraw`)
   - For Node sources, the water is added to the node's diversion (`_diversion`)

2. **Destination Component**:
   - The water is added to the destination component's inflow through the time series connection
   - This affects the water balance calculation in the destination component's `finalizeSolution` method

3. **Conservation of Mass**:
   - The amount of water withdrawn from the source equals the amount delivered to the destination
   - The flow rate is determined by the pump's physical properties and power input

## Example

Consider a WaterPump that transfers water from a Reservoir to a Node:

1. The WaterPump calculates a flow rate of 10 m³/s based on its physical properties and power input
2. The `updateWaterBalance` method is called with the current date
3. The source Reservoir's withdrawal is increased by 10 m³/s
4. The destination Node receives 10 m³/s through its inflow time series
5. Both components account for this water movement in their water balance calculations

## Benefits

This water balance implementation provides several benefits:

1. **Conservation of Mass**: Ensures that water is neither created nor destroyed in the model
2. **Accurate Accounting**: Properly tracks water movement between components
3. **Transparency**: Uses time series with unique identifiers to make water movement visible
4. **Flexibility**: Works with any combination of Node and Reservoir components
5. **Integration**: Seamlessly integrates with the existing water balance mechanisms in the model

## Conclusion

The WaterPump class implements a robust water balance mechanism that ensures proper accounting of water as it moves between components in the model. This implementation maintains conservation of mass and integrates seamlessly with the existing water balance mechanisms in the model.

## Constraint Handling and Priorities

The water balance mechanism respects reservoir operating constraints according to the following priority order:

1. **Source Reservoir Minimum Pool**
   - If source reservoir is at minimum pool, pump withdrawal may be reduced or stopped
   - Handled in Reservoir::finalizeSolution before other water transfers
   - Will reduce withdrawals to maintain minimum pool level
   - Cannot be overridden by pump operations

2. **Source Reservoir Required Releases**
   - After minimum pool is protected, required releases take precedence over pump withdrawals
   - Pump withdrawal may be reduced if there is insufficient water for both release and withdrawal

3. **Pump Withdrawals**
   - Lowest priority in the source reservoir's water balance
   - Only allowed to withdraw remaining available water after higher priority constraints
   - Formula for maximum withdrawal when other constraints are active:
     ```
     maxWithdrawal = 2/timestep * (storage_change + avg_inflow - avg_release) - start_withdraw
     ```

### Anti-oscillation Protection
To prevent operational instability when constraints force withdrawal reductions:
1. Maximum withdrawal is averaged with available inflow when reductions are needed
2. Uses semi-implicit solution considering storage changes
3. Special handling when source reservoir is at minimum pool
