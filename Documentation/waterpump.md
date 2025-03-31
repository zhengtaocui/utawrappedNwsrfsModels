# WaterPump Class Documentation

## Overview

The `WaterPump` class models a water pump within a reservoir system. It simulates the physical and operational characteristics of pumping water from a source component to a destination component. The class is implemented as a `Component` class, allowing it to be a standalone entity in the model topology.

## Class Hierarchy

```
Component
    └── WaterPump
```

## Key Features

- Models physical properties of pumps and pipes
- Supports multiple operation modes (continuous, scheduled, rule-based)
- Calculates flow rates based on hydraulic principles
- Tracks pump status and operation over time
- Connects source and destination components (Nodes or Reservoirs)
- Maintains water balance between source and destination components
- Tracks energy consumption and water discharge with unique time series identifiers

## Physical Model

The WaterPump class implements a physical model that accounts for:

- Pump efficiency
- Pipe characteristics (length, diameter, roughness)
- Height difference between source and destination
- Power input requirements
- Hydraulic calculations (head loss, pump head, flow rate)

## Operation Modes

The WaterPump supports three operation modes:

1. **Continuous Mode** (`PUMP_MODE_CONTINUOUS`): The pump operates continuously regardless of time.
2. **Scheduled Mode** (`PUMP_MODE_SCHEDULED`): The pump operates according to a defined schedule with start and end dates.
3. **Rule-Based Mode** (`PUMP_MODE_RULE_BASED`): The pump operates based on conditions such as:
   - Minimum source water level
   - Maximum destination water level
   - Minimum available power

## Attributes

### Physical Properties

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| `pumpEfficiency` | Efficiency of the pump (0-1) | 0.8 |
| `pipeLength` | Length of the pipe (m) | 100.0 |
| `pipeDiameter` | Diameter of the pipe (m) | 0.1 |
| `pipeRoughness` | Roughness coefficient of the pipe | 0.00015 |
| `waterDensity` | Density of water (kg/m³) | 997.0 |
| `gravity` | Gravitational acceleration (m/s²) | 9.81 |
| `flowRate` | Calculated flow rate (m³/s) | 0.0 |
| `headLoss` | Calculated head loss (m) | 0.0 |
| `pumpHead` | Calculated pump head (m) | 0.0 |
| `heightDifference` | Height difference between source and destination (m) | 0.0 |
| `powerInput` | Power input to the pump (W) | 0.0 |

### Source and Destination

| Attribute | Description |
|-----------|-------------|
| `_source` | Pointer to source component (Node or Reservoir) |
| `_destination` | Pointer to destination component (Node or Reservoir) |
| `_sourceType` | Type of source (0 = Node, 1 = Reservoir) |
| `_destinationType` | Type of destination (0 = Node, 1 = Reservoir) |
| `_sourceID` | ID of source component |
| `_destinationID` | ID of destination component |

### Operation Parameters

| Attribute | Description |
|-----------|-------------|
| `_operationMode` | Operation mode (0 = continuous, 1 = scheduled, 2 = rule-based) |
| `_startDate` | Start date for scheduled operation |
| `_endDate` | End date for scheduled operation |
| `_pumpStatus` | Current status (0 = off, 1 = on) |
| `_minSourceLevel` | Minimum source level for rule-based operation |
| `_maxDestLevel` | Maximum destination level for rule-based operation |
| `_minPowerAvailable` | Minimum power required for operation |

### Time Series

| Attribute | Description |
|-----------|-------------|
| `_flow_ts` | Time series for flow rate |
| `_power_ts` | Time series for power input |
| `_status_ts` | Time series for pump status |
| `_source_withdraw_ts` | Time series for water withdrawn from source |
| `_dest_inflow_ts` | Time series for water delivered to destination |

## Methods

### Constructors and Initialization

```cpp
WaterPump();                           // Default constructor
WaterPump(Reservoir* owner);           // Constructor with owner
WaterPump(const WaterPump&, Reservoir*); // Copy constructor
virtual ~WaterPump();                  // Destructor
int initialize();                      // Initialize data members
```

### Configuration

```cpp
int construct(char**, int);            // Parse parameters from config
WaterPump* copy(Component*);           // Calls copy constructor
int freeDataSpace();                   // Free allocated memory
```

### Simulation

```cpp
int solveMethod(TSDate&, int, double** = NULL);  // Main simulation method
bool isOperational(TSDate& currentDate) const;   // Check if pump should operate based on date
bool shouldPumpBeOn(TSDate& currentDate) const;  // Check if pump should be on based on rules
void setPumpStatus(int status);                  // Set pump status
int setupWaterBalanceConnections();             // Set up water balance connections
void updateWaterBalance(TSDate& date);          // Update water balance in source and destination
```

### Calculation Methods

```cpp
double calculateReynoldsNumber(double flowVelocity, double waterViscosity) const;
double calculateFrictionFactor(double reynoldsNumber) const;
double calculateHeadLoss(double flowVelocity);
double calculatePumpHead(double reservoirHeightDifference, double flowVelocity);
double calculateFlowRate(double reservoirHeightDifference, double powerInput);
```

### Accessors

```cpp
double getFlowRate() const;            // Get current flow rate
double getHeadLoss() const;            // Get current head loss
double getPumpHead() const;            // Get current pump head
int getPumpStatus() const;             // Get current pump status
Component* getSource() const;          // Get source component
Component* getDestination() const;     // Get destination component
void setSource(Component* source);     // Set source component
void setDestination(Component* destination); // Set destination component
```

### Output

```cpp
int print(FILE*);                      // Print pump information
```

## Configuration Parameters

The WaterPump class accepts the following parameters in its configuration:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `EFFICIENCY` | Pump efficiency (0-1) | `EFFICIENCY 0.85` |
| `PIPE_LENGTH` | Length of the pipe (m) | `PIPE_LENGTH 150.0` |
| `PIPE_DIAMETER` | Diameter of the pipe (m) | `PIPE_DIAMETER 0.15` |
| `PIPE_ROUGHNESS` | Roughness coefficient of the pipe | `PIPE_ROUGHNESS 0.0002` |
| `HEIGHT_DIFFERENCE` | Height difference (m) | `HEIGHT_DIFFERENCE 25.0` |
| `POWER_INPUT` | Power input to the pump (W) | `POWER_INPUT 5000.0` |
| `SOURCE` | Source component ID and type | `SOURCE Node1 NODE` |
| `DESTINATION` | Destination component ID and type | `DESTINATION Reservoir1 RESERVOIR` |
| `OPERATION_MODE` | Operation mode | `OPERATION_MODE RULE_BASED` |
| `START_DATE` | Start date for scheduled operation | `START_DATE 01/01/2023` |
| `END_DATE` | End date for scheduled operation | `END_DATE 12/31/2023` |
| `MIN_SOURCE_LEVEL` | Minimum source level | `MIN_SOURCE_LEVEL 10.0` |
| `MAX_DEST_LEVEL` | Maximum destination level | `MAX_DEST_LEVEL 50.0` |
| `MIN_POWER_AVAILABLE` | Minimum power required | `MIN_POWER_AVAILABLE 1000.0` |
| `FLOW_TS` | Flow time series specification | `FLOW_TS [time series spec]` |
| `POWER_TS` | Power time series specification | `POWER_TS [time series spec]` |
| `STATUS_TS` | Status time series specification | `STATUS_TS [time series spec]` |

## Configuration Examples

### Example 1: Basic WaterPump Configuration

The WaterPump can be defined in the model configuration file as follows:

```
# In the topology section
BEGIN_TOPOLOGY
  # Define the source node
  BEGIN_COMPONENT
    ID SourceNode
    TYPE NODE
    INFLOW 100.0
  END_COMPONENT

  # Define the destination reservoir
  BEGIN_COMPONENT
    ID DestReservoir
    TYPE RESERVOIR
    ELEVATION_AREA
      0.0  0.0
      10.0 100.0
      20.0 200.0
      30.0 300.0
    END_ELEVATION_AREA
    MIN_POOL 10.0
    INIT_POOL 15.0
  END_COMPONENT

  # Define the pump as a method of a reservoir
  BEGIN_COMPONENT
    ID PumpReservoir
    TYPE RESERVOIR
    ELEVATION_AREA
      0.0  0.0
      5.0  50.0
      10.0 100.0
    END_ELEVATION_AREA
    MIN_POOL 5.0
    INIT_POOL 7.5

    # Define the pump method
    BEGIN_METHOD
      ID Pump1
      TYPE WATERPUMP
      EFFICIENCY 0.85
      PIPE_LENGTH 150.0
      PIPE_DIAMETER 0.15
      PIPE_ROUGHNESS 0.0002
      HEIGHT_DIFFERENCE 25.0
      POWER_INPUT 5000.0
      SOURCE SourceNode NODE
      DESTINATION DestReservoir RESERVOIR
      OPERATION_MODE CONTINUOUS
    END_METHOD
  END_COMPONENT
END_TOPOLOGY
```

### Example 2: Scheduled Operation WaterPump

This example shows a pump that operates on a schedule:

```
BEGIN_METHOD
  ID ScheduledPump
  TYPE WATERPUMP
  EFFICIENCY 0.9
  PIPE_LENGTH 200.0
  PIPE_DIAMETER 0.2
  PIPE_ROUGHNESS 0.0001
  HEIGHT_DIFFERENCE 30.0
  POWER_INPUT 7500.0
  SOURCE UpperReservoir RESERVOIR
  DESTINATION LowerReservoir RESERVOIR
  OPERATION_MODE SCHEDULED
  START_DATE 06/01/2023 00:00:00
  END_DATE 09/30/2023 23:59:59
END_METHOD
```

### Example 3: Rule-Based Operation WaterPump

This example shows a pump that operates based on water levels and available power:

```
BEGIN_METHOD
  ID RuleBasedPump
  TYPE WATERPUMP
  EFFICIENCY 0.85
  PIPE_LENGTH 150.0
  PIPE_DIAMETER 0.15
  PIPE_ROUGHNESS 0.0002
  HEIGHT_DIFFERENCE 25.0
  POWER_INPUT 5000.0
  SOURCE SourceReservoir RESERVOIR
  DESTINATION DestReservoir RESERVOIR
  OPERATION_MODE RULE_BASED
  MIN_SOURCE_LEVEL 15.0  # Only pump if source level is above 15.0
  MAX_DEST_LEVEL 45.0    # Only pump if destination level is below 45.0
  MIN_POWER_AVAILABLE 4000.0  # Only pump if at least 4000W power is available
END_METHOD
```

### Example 4: WaterPump with Energy Consumption and Water Discharge Tracking

This example shows a pump that tracks energy consumption and water discharge using time series:

```
BEGIN_METHOD
  ID TimeSeriesPump
  TYPE WATERPUMP
  EFFICIENCY 0.85
  PIPE_LENGTH 150.0
  PIPE_DIAMETER 0.15
  PIPE_ROUGHNESS 0.0002
  HEIGHT_DIFFERENCE 25.0
  POWER_INPUT 5000.0  # Base power input in watts

  # Track water discharge (flow rate) with a unique identifier
  FLOW_TS
    ID PumpStation.TimeSeriesPump.FLOW.1HOUR.SIM  # Unique identifier for export
    FILE pump_flow_output.csv  # Output file for local storage
    FORMAT CSV
    UNITS CMS  # Cubic meters per second
    DESCRIPTION "Water discharge from pump"
  END_FLOW_TS

  # Track energy consumption with a unique identifier
  POWER_TS
    ID PumpStation.TimeSeriesPump.POWER.1HOUR.SIM  # Unique identifier for export
    FILE pump_energy_output.csv  # Output file for local storage
    FORMAT CSV
    UNITS WATTS  # Power consumption in watts
    DESCRIPTION "Energy consumption by pump"
  END_POWER_TS

  # Track pump operational status with a unique identifier
  STATUS_TS
    ID PumpStation.TimeSeriesPump.STATUS.1HOUR.SIM  # Unique identifier for export
    FILE pump_status_output.csv  # Output file for local storage
    FORMAT CSV
    UNITS NONE  # 0 = off, 1 = on
    DESCRIPTION "Pump operational status"
  END_STATUS_TS

  SOURCE SourceReservoir RESERVOIR
  DESTINATION DestReservoir RESERVOIR
  OPERATION_MODE RULE_BASED
  MIN_SOURCE_LEVEL 10.0
  MAX_DEST_LEVEL 50.0
END_METHOD
```

These time series can then be exported alongside other model outputs using the `TSOUTPUT` directive in the model configuration.

## Integration with Reservoir System

The WaterPump class integrates with the reservoir system by:

1. Being a standalone Component in the model topology
2. Connecting to source and destination components (Nodes or Reservoirs)
3. Maintaining water balance between source and destination components
4. Participating in the simulation time step through the `solveMethod` call

## Water Balance Implementation

The WaterPump class carefully maintains water balance between source and destination components through a special tie mechanism:

1. **Special Tie Time Series**:
   - `_source_withdraw_ts`: Tracks water withdrawn from the source component
   - `_dest_inflow_ts`: Tracks water delivered to the destination component

2. **Water Balance Setup**:
   - The `setupWaterBalanceConnections()` method establishes the connections between the pump and its source/destination components
   - Special identifiers are created for the time series to track water movement
   - The destination component receives the pump's outflow through its inflow time series

3. **Water Balance Updates**:
   - The `updateWaterBalance(TSDate&)` method is called during each simulation time step
   - For Reservoir sources, the withdrawal is added to the reservoir's `_withdraw` value
   - For Node sources, the diversion is added to the node's `_diversion` value
   - The destination component receives the water through its inflow time series

4. **Conservation of Mass**:
   - The water withdrawn from the source equals the water delivered to the destination
   - The flow rate is determined by the pump's physical properties and power input
   - All water movement is tracked through time series with unique identifiers

This implementation ensures that water balance is maintained throughout the system, with the pump acting as a transfer mechanism between components.

## Hydraulic Calculations

The WaterPump class performs several hydraulic calculations:

1. **Reynolds Number**: Determines the flow regime (laminar or turbulent)
2. **Friction Factor**: Calculated using the Colebrook-White equation
3. **Head Loss**: Calculated using the Darcy-Weisbach equation
4. **Pump Head**: Calculated based on height difference and flow velocity
5. **Flow Rate**: Calculated based on power input and hydraulic conditions

## Time Series Support

The WaterPump class supports five time series that can be used to track key metrics and export them with unique identifiers:

1. **Flow Time Series** (`_flow_ts`):
   - Records the water discharge (flow rate) over time
   - Can be exported with a unique identifier following the standard format: `Location.Source.Type.Interval.Scenario`
   - Typically uses CMS (cubic meters per second) as units
   - Example identifier: `PumpStation.MainPump.FLOW.1HOUR.OBS`

2. **Power Time Series** (`_power_ts`):
   - Can provide time-varying power input or track energy consumption
   - When used as input, provides variable power to the pump over time
   - When used as output, records the actual power consumption
   - Example identifier: `PumpStation.MainPump.POWER.1HOUR.OBS`

3. **Status Time Series** (`_status_ts`):
   - Records the pump status (on/off) over time
   - Useful for operational analysis and reporting
   - Example identifier: `PumpStation.MainPump.STATUS.1HOUR.OBS`

4. **Source Withdrawal Time Series** (`_source_withdraw_ts`):
   - Records the water withdrawn from the source component
   - Used for water balance accounting
   - Connected to the source component as a special tie
   - Example identifier: `PumpStation.MainPump.SOURCEWITHDRAW.1HOUR.OBS`

5. **Destination Inflow Time Series** (`_dest_inflow_ts`):
   - Records the water delivered to the destination component
   - Used for water balance accounting
   - Connected to the destination component as a special tie
   - Example identifier: `PumpStation.MainPump.DESTINFLOW.1HOUR.OBS`

These time series can be configured in the model setup and then exported to files for analysis or visualization. The time series use the standard `HourTS` class which supports various export formats.

## Exporting Time Series Data

To export the WaterPump time series data with unique identifiers, you can use the `TSOUTPUT` directive in your model configuration. This allows the time series to be exported alongside other model outputs like reservoir discharge and water surface elevation.

### Example Time Series Export Configuration

```
# In the model configuration file
BEGIN_TSOUTPUT
  # Export pump flow rate time series
  TSOUTPUT FLOW PumpStation.MainPump.FLOW.1HOUR.OBS

  # Export pump power consumption time series
  TSOUTPUT POWER PumpStation.MainPump.POWER.1HOUR.OBS

  # Export pump status time series
  TSOUTPUT STATUS PumpStation.MainPump.STATUS.1HOUR.OBS
END_TSOUTPUT
```

The exported time series will follow the standard identifier format used throughout the model:

```
Location.Source.Type.Interval.Scenario
```

Where:
- **Location**: Typically the component ID (e.g., "PumpStation")
- **Source**: Usually the method ID (e.g., "MainPump")
- **Type**: The data type (e.g., "FLOW", "POWER", "STATUS")
- **Interval**: The time step (e.g., "1HOUR")
- **Scenario**: The scenario identifier (e.g., "OBS" for observed/simulated data)

This allows the pump's water discharge and energy consumption to be tracked and analyzed alongside other model outputs.

## Error Handling

The WaterPump class includes validation of parameters and error handling:

- Checks for valid pump efficiency (0-1)
- Ensures positive values for pipe length and diameter
- Validates source and destination components
- Handles missing or invalid parameters

## Implementation Files

The WaterPump class is implemented across several files:

- `include/WaterPump.h`: Class definition
- `src/model_topology/WaterPump_Constructors.cxx`: Constructors
- `src/model_topology/WaterPump_initialize.cxx`: Initialization
- `src/model_topology/WaterPump_construct.cxx`: Parameter parsing
- `src/model_topology/WaterPump_solveMethod.cxx`: Main simulation method
- `src/model_topology/WaterPump_operations.cxx`: Operation mode handling
- `src/model_topology/WaterPump_calculations.cxx`: Hydraulic calculations
- `src/model_topology/WaterPump_waterBalance.cxx`: Water balance handling
- `src/model_topology/WaterPump_accessors.cxx`: Accessor methods

## Complete Model Configuration Example

Here's an example of a complete model configuration file that includes a WaterPump:

```
# Model configuration file with WaterPump example

# Define the simulation time period
BEGIN_CONTROL
  START_DATE 01/01/2023 00:00:00
  END_DATE 12/31/2023 23:59:59
  TIME_STEP 1 HOUR
END_CONTROL

# Define the model topology
BEGIN_TOPOLOGY
  # Source reservoir
  BEGIN_COMPONENT
    ID UpperReservoir
    TYPE RESERVOIR
    ELEVATION_AREA
      100.0 0.0
      110.0 1000000.0
      120.0 2000000.0
      130.0 3000000.0
    END_ELEVATION_AREA
    MIN_POOL 105.0
    INIT_POOL 115.0
    MAX_POOL 125.0

    # Define inflow to the upper reservoir
    BEGIN_METHOD
      ID Inflow1
      TYPE INFLOW
      INFLOW_TS
        FILE upper_inflow.csv
        FORMAT CSV
        UNITS CMS
      END_INFLOW_TS
    END_METHOD
  END_COMPONENT

  # Destination reservoir
  BEGIN_COMPONENT
    ID LowerReservoir
    TYPE RESERVOIR
    ELEVATION_AREA
      50.0 0.0
      60.0 1500000.0
      70.0 3000000.0
      80.0 4500000.0
    END_ELEVATION_AREA
    MIN_POOL 55.0
    INIT_POOL 65.0
    MAX_POOL 75.0

    # Define outflow from the lower reservoir
    BEGIN_METHOD
      ID Outflow1
      TYPE SETRELEASE
      RELEASE 50.0
    END_METHOD
  END_COMPONENT

  # Water Pump as a standalone component
  BEGIN_COMPONENT
    ID MainPump
    TYPE WATERPUMP
    EFFICIENCY 0.85
    PIPE_LENGTH 500.0
    PIPE_DIAMETER 0.3
    PIPE_ROUGHNESS 0.0002
    HEIGHT_DIFFERENCE 50.0  # Height difference between reservoirs
    POWER_INPUT 10000.0
    SOURCE UpperReservoir RESERVOIR
    DESTINATION LowerReservoir RESERVOIR

      # Use rule-based operation
      OPERATION_MODE RULE_BASED
      MIN_SOURCE_LEVEL 110.0  # Only pump if upper reservoir level is above 110.0
      MAX_DEST_LEVEL 70.0     # Only pump if lower reservoir level is below 70.0

      # Track water discharge with unique identifier
      FLOW_TS
        ID PumpStation.MainPump.FLOW.1HOUR.SIM  # Unique identifier for export
        FILE pump_flow_output.csv
        FORMAT CSV
        UNITS CMS
        DESCRIPTION "Water discharge from pump"
      END_FLOW_TS

      # Track energy consumption with unique identifier
      POWER_TS
        ID PumpStation.MainPump.POWER.1HOUR.SIM  # Unique identifier for export
        FILE pump_energy_output.csv
        FORMAT CSV
        UNITS WATTS
        DESCRIPTION "Energy consumption by pump"
      END_POWER_TS

      # Track operational status with unique identifier
      STATUS_TS
        ID PumpStation.MainPump.STATUS.1HOUR.SIM  # Unique identifier for export
        FILE pump_status_output.csv
        FORMAT CSV
        UNITS NONE
        DESCRIPTION "Pump operational status"
      END_STATUS_TS
    END_METHOD
  END_COMPONENT
END_TOPOLOGY

# Define any rules or constraints
BEGIN_RULES
  # Example rule to prioritize pumping during high inflow periods
  RULE HighInflowPumping
    IF UpperReservoir.Inflow1.Inflow > 100.0
    THEN PumpStation.MainPump.POWER_INPUT = 15000.0
    ELSE PumpStation.MainPump.POWER_INPUT = 10000.0
  END_RULE
END_RULES

# Define time series outputs for export
BEGIN_TSOUTPUT
  # Export reservoir water levels
  TSOUTPUT POOL UpperReservoir.POOL.1HOUR.SIM
  TSOUTPUT POOL LowerReservoir.POOL.1HOUR.SIM

  # Export pump metrics with unique identifiers
  TSOUTPUT FLOW PumpStation.MainPump.FLOW.1HOUR.SIM  # Water discharge
  TSOUTPUT POWER PumpStation.MainPump.POWER.1HOUR.SIM  # Energy consumption
  TSOUTPUT STATUS PumpStation.MainPump.STATUS.1HOUR.SIM  # Operational status
END_TSOUTPUT
```

This example demonstrates:

1. A complete model with start/end dates and time step
2. Three components: source reservoir, destination reservoir, and pump station
3. A WaterPump method that transfers water from the upper to lower reservoir
4. Rule-based operation based on reservoir levels
5. Time series tracking of water discharge and energy consumption with unique identifiers
6. A rule that adjusts pump power based on inflow conditions
7. Export configuration for pump metrics alongside standard reservoir outputs
