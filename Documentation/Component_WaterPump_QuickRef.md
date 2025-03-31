# WaterPump Class Documentation

## Overview

The WaterPump class represents a water pump that can transfer water between components in the model. The pump can be connected to either Node or Reservoir components as source and destination. It supports various operation modes including continuous, scheduled, and rule-based operation. The WaterPump is implemented as a Component class, allowing it to be a standalone entity in the model topology.

## Key Features

- Physical pump properties (efficiency, pipe dimensions, etc.)
- Source and destination connectivity to Node or Reservoir components
- Multiple operation modes:
  - Continuous: Pump operates all the time
  - Scheduled: Pump operates within a specified date range
  - Rule-based: Pump operates based on conditions like water levels
- Time series support for flow, power, and status
- Water balance maintenance between source and destination components
- Energy consumption and water discharge tracking with unique identifiers

## Configuration Parameters

### Physical Properties

- `EFFICIENCY`: Pump efficiency (0.0-1.0)
- `PIPE_LENGTH`: Length of pipe in meters
- `PIPE_DIAMETER`: Diameter of pipe in meters
- `PIPE_ROUGHNESS`: Pipe roughness coefficient in meters
- `HEIGHT_DIFFERENCE`: Height difference between source and destination in meters
- `POWER_INPUT`: Power input to the pump in watts

### Source and Destination

- `SOURCE`: Source component ID and type (NODE or RESERVOIR)
- `DESTINATION`: Destination component ID and type (NODE or RESERVOIR)

### Operation Mode

- `OPERATION_MODE`: Operation mode (CONTINUOUS, SCHEDULED, or RULE_BASED)

### Schedule Parameters (for SCHEDULED mode)

- `START_DATE`: Start date for pump operation (MM/DD/YYYY HH:MM:SS)
- `END_DATE`: End date for pump operation (MM/DD/YYYY HH:MM:SS)

### Rule Parameters (for RULE_BASED mode)

- `MIN_SOURCE_LEVEL`: Minimum source level to operate
- `MAX_DEST_LEVEL`: Maximum destination level to operate
- `MIN_POWER_AVAILABLE`: Minimum power required to operate

### Time Series (optional)

- `FLOW_TS`: Flow time series file
- `POWER_TS`: Power input time series file
- `STATUS_TS`: Pump status time series file

The WaterPump also maintains internal time series for water balance:
- Source withdrawal time series: Tracks water withdrawn from source
- Destination inflow time series: Tracks water delivered to destination

## Example Configuration

```
# Basic physical properties
EFFICIENCY 0.85
PIPE_LENGTH 150.0
PIPE_DIAMETER 0.15
PIPE_ROUGHNESS 0.0002
HEIGHT_DIFFERENCE 25.0
POWER_INPUT 5000.0

# Source and destination
SOURCE UpperReservoir RESERVOIR
DESTINATION LowerReservoir RESERVOIR

# Operation mode
OPERATION_MODE RULE_BASED
MIN_SOURCE_LEVEL 100.0
MAX_DEST_LEVEL 200.0
MIN_POWER_AVAILABLE 4000.0
```

## How It Works

1. The WaterPump is initialized with physical properties and connectivity information.
2. During simulation, the pump's operation is determined by its operation mode:
   - In continuous mode, the pump is always on.
   - In scheduled mode, the pump operates within the specified date range.
   - In rule-based mode, the pump operates when all rule conditions are met.
3. When the pump is on, it calculates flow based on physical properties and power input.
4. The calculated flow affects the water balance of the connected components:
   - Water is withdrawn from the source component (added to withdrawal or diversion)
   - Water is delivered to the destination component (added to inflow)
   - Special tie time series track the water movement between components

## Implementation Details

The WaterPump class is implemented as a Component class, which means it's a standalone entity in the model topology. It can pump water between any combination of Node and Reservoir components by specifying the source and destination.

The flow calculation takes into account pipe characteristics, height difference, and pump efficiency to determine the flow rate based on the power input.

Water balance is carefully maintained through special tie connections between the pump and its source/destination components. The water withdrawn from the source equals the water delivered to the destination, ensuring conservation of mass throughout the system.

## Priority Handling

When operating as part of a reservoir system, WaterPump operations follow a strict priority order:

1. **Source Reservoir Constraints**
   - Minimum pool elevation must be maintained (highest priority)
   - Required releases must be met (second priority)
   - Pump withdrawals are handled last (lowest priority)
   - When water is limited, pump withdrawals are reduced or stopped

2. **Destination Reservoir Integration**
   - Pumped water is treated as inflow
   - Participates in normal water balance equations
   - Can assist in maintaining destination minimum pool

## Water Balance Integration

The WaterPump maintains water balance through:

1. **Special Tie System**
   - Source withdrawals tracked with `_source_withdraw_ts`
   - Destination inflows tracked with `_dest_inflow_ts`
   - Ensures no water is lost in transfer

2. **Flow Calculations**
   - Based on pump physical properties and power input
   - Adjusted if source constraints require reduced withdrawal
   - Anti-oscillation protection when near constraint boundaries

3. **Time Series Tracking**
   - All transfers have unique identifiers
   - Can be exported alongside other model outputs
   - Enables verification of water balance
