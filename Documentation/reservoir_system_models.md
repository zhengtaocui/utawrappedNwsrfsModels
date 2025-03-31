# Reservoir System Models Documentation

## Overview
The reservoir system implements a sophisticated multi-reservoir operation model with support for flood control, water supply, and environmental flow requirements. The system consists of 5 interconnected reservoirs, each with specific operational rules and constraints.

## Core Components

### 1. Reservoir State Management
Each reservoir maintains several key state variables:
- Pool elevation
- Storage volume 
- Inflow
- Release
- Withdrawal
- Flood storage
- Percent full status

### 2. Priority-Based Operation Rules
The system follows a strict priority order for operations:
1. Minimum pool protection (highest priority)
2. Required minimum releases
3. Flood control operations
4. Target elevation maintenance
5. Water supply withdrawals (lowest priority)

### 3. Reservoir Components

#### State Variables
- **Storage Components**:
  - Current storage
  - Maximum storage
  - Minimum storage (flood pool bottom)
  - Flood storage capacity
  
- **Flow Components**:
  - Inflow (observed and computed)
  - Release rates
  - Withdrawal rates
  - Spillway discharge

- **Elevation Components**:
  - Current pool elevation
  - Target elevation
  - Minimum pool elevation
  - Maximum pool elevation

#### Key Methods
- Mass balance calculations
- Storage-elevation conversions
- Release calculations
- Withdrawal management
- Spillway operations

### 4. Inter-reservoir Coordination

#### System-wide Features
- Percent full calculations across all reservoirs
- Coordinated release decisions
- Channel capacity constraints
- System-wide flood control

#### Index-based Operations
- Individual reservoir fullness index (0-200 scale)
- System-wide percent full calculations
- Relative storage comparisons between reservoirs

## Operational Logic

### 1. Storage Management
```
Flood Storage Calculation:
- Bottom of flood pool = 0
- Storage calculated using elevation-storage curves
- Results in acre-feet
```

### 2. Fullness Tracking
```
Percent Full Calculation:
- 0% = Bottom of flood pool
- 100% = Top of flood pool
- Values >100% indicate exceeding flood pool capacity
```

### 3. Flow Routing
- Local inflow incorporation
- Flow attenuation and lag time calculations
- Channel capacity constraints
- Coordinated releases between reservoirs

### 4. Special Features

#### Local Flow Integration
- Each reservoir processes local area flows
- HMLT2 flow routing with lag/attenuation
- Combined flow calculations (e.g., HMLT2/GAST2)

#### Channel Capacity Management
- Dynamic capacity based on pool elevations
- Modified capacity rules for extended high-flow periods
- Available flow calculations for reservoir releases

## Individual Reservoir Characteristics

### Belton Reservoir (BLN)
- Primary flood control reservoir
- Variable channel capacity based on pool elevation
- 62.1% of storage space contributing to LRIT2 gage
- Complex release rules based on multiple indexes

### Stillhouse Reservoir (STI)
- Secondary flood control
- 37.9% of LRIT2 storage contribution
- Coordinated operations with Belton

### Georgetown Reservoir (GGL)
- Tertiary flood control
- Evaporation management
- Diversion capabilities

### Granger Reservoir (GNG)
- Quaternary flood control
- Local flow management
- Complex withdrawal rules

### Proctor Reservoir (PCT)
- Upstream-most reservoir
- Initial flow regulation
- Storage management for system

## Model Integration Features

### 1. Anti-oscillation Mechanisms
- Sophisticated algorithms to prevent operational instability
- Gradual transition between operational states
- Release rate smoothing

### 2. Mass Balance Enforcement
- Continuous water balance calculations
- Storage accounting
- Loss tracking (evaporation, seepage)

### 3. Safety Constraints
- Minimum pool protection
- Maximum release limitations
- Spillway management
- Flood control rules

## Implementation Notes

### Key Files
- `Reservoir.h`: Core reservoir class definition
- `Reservoir_finalizeSolution.cxx`: Solution finalization logic
- `Reservoir_initialize.cxx`: State initialization
- `Reservoir_setStates.cxx`: State management

### Critical Methods
```cpp
// Primary operational sequence
1. State initialization
2. Inflow processing
3. Release calculations
4. Storage updates
5. State finalization
```

### Operational Considerations
- All elevations managed in consistent units
- Flow rates in standard units
- Storage volumes in acre-feet
- Time steps configurable but typically 6-hour

### System Requirements
- Input data requirements
- Processing sequence
- Output specifications
- Error handling and logging