# Reservoir Operations Documentation

## Available Operations

### 1. Basic Control Operations
- **Pool Elevation Control (PELV)**
  - Monitor and set reservoir water levels
  - Input type: `PELV`
  - Units: Meters (M)
  - Time interval: 6 hours
  - Example: `INPUT PCTT2 PELV 6 PCT_POOL`

- **Release Management (RQOT)**
  - Control outflow from reservoirs
  - Input/Output type: `RQOT`
  - Units: Cubic meters per second (CMS)
  - Time interval: 6 hours
  - Example: `INPUT PCTT2 RQOT 6 PCT_RELEASE`

- **Inflow Monitoring (RQIN)**
  - Track and compute reservoir inflows
  - Input type: `RQIN`
  - Units: Cubic meters per second (CMS)
  - Time interval: 6 hours
  - Example: `INPUT PCTT2INF RQIN 6 PCT_INFLOW`

### 2. Environmental Operations
- **Rainfall Management (MAP)**
  - Monitor precipitation input
  - Input type: `MAP`
  - Units: Millimeters (MM)
  - Time interval: 6 hours
  - Example: `INPUT PCTT2 MAP 6 PCT_RAIN`

- **Evaporation Tracking (MAPE)**
  - Track evaporation losses
  - Input type: `MAPE`
  - Units: Millimeters (MM)
  - Time interval: 24 hours
  - Example: `INPUT PCTT2 MAPE 24 PCT_EVAP`

### 3. Storage and Capacity Operations
- **Storage Monitoring (SRSO)**
  - Track reservoir storage volumes
  - Output type: `SRSO`
  - Example: `OUTPUT PCT_STOR SRSO 6 PCT_FSTORAGE`

- **Percent Full Calculation (SQIN)**
  - Calculate reservoir capacity percentage
  - Output type: `SQIN`
  - Example: `OUTPUT PCT_PF SQIN 6 PCT_PERCENTF`

### 4. Advanced Operations
- **Local Flow Integration (SQIN)**
  - Manage local inflow contributions
  - Input type: `SQIN`
  - Units: Cubic meters per second (CMS)
  - Example: `INPUT HMLT2LCL SQIN 6 HMLT2_LOCAL`

- **Withdrawal Management (SDQI)**
  - Control water withdrawals
  - Output type: `SDQI`
  - Example: `OUTPUT GNG_W SDQI 6 GNG_SIMWITH`

- **Index Value Computation**
  - Calculate various operational indices
  - Type: `SQIN`
  - Examples:
    * System index: `OUTPUT SYS_PF SQIN 6 SYS_PERCENTF`
    * Individual reservoir index: `OUTPUT BLN_INDX SQIN 6 BLN_INDEX`

## Time Steps and Intervals
- Standard operation interval: 6 hours
- Evaporation measurement interval: 24 hours
- All operations synchronized to system time step

## Operation Constraints
1. **Physical Constraints**
   - Maximum/minimum pool elevations
   - Release capacity limits
   - Storage capacity boundaries

2. **Operational Rules**
   - Priority-based release schedules
   - Environmental flow requirements
   - Flood control protocols

3. **System Integration**
   - Multi-reservoir coordination
   - Cascade effects management
   - System-wide optimization

## Monitoring and Control Points
1. **Primary Control Points**
   - Pool elevation (PELV)
   - Release rates (RQOT)
   - Inflow monitoring (RQIN)

2. **Secondary Control Points**
   - Local inflows (SQIN)
   - Withdrawals (SDQI)
   - Storage levels (SRSO)

3. **Environmental Monitoring**
   - Rainfall (MAP)
   - Evaporation (MAPE)
   - System indices (SQIN)

## Operation Sequence
1. Input Processing
   - Read current states
   - Process environmental data
   - Calculate inflows

2. Operation Execution
   - Apply control rules
   - Calculate releases
   - Update storage states

3. Output Generation
   - Record new states
   - Calculate performance indices
   - Update monitoring points