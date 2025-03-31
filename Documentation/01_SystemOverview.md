# RESJ (Joint Reservoir Regulation) System Overview

## Purpose
The RESJ system is designed for managing and regulating multiple interconnected reservoirs. It processes time series data, handles reservoir operations, and manages water resources across multiple reservoirs including:
- Proctor (PCT)
- Belton (BLN)
- Stillhouse (STI)
- Georgetown (GGL)
- Granger (GNG)

## Core Components

### 1. Input Processing
- Time series data (ts.txt)
- Parameter files (params.txt)
- Initial states (statesI.txt)
- Previous parameters for carryover

### 2. Data Management
- Time Series Processing
  - Pool elevations
  - Releases
  - Inflows
  - Local flows
  - Rainfall/Evaporation data

### 3. Operation Types
- INPUT operations
  - Pool elevation monitoring
  - Release tracking
  - Inflow computation
  - Local flow monitoring
  - Rainfall/Evaporation tracking

- OUTPUT operations
  - Simulated releases
  - Simulated pool elevations
  - Percentage full calculations
  - Storage tracking
  - Index value computations

### 4. State Management
- Carryover state handling
- Parameter change management
- State persistence between runs

## Technical Specifications

### Time Series Management
- Configurable timesteps (6-hour default)
- Multi-reservoir coordination
- State preservation between runs

### Data Processing Capabilities
- Real-time data ingestion
- Historical data processing
- Forecast integration
- Multi-reservoir coordination

### Key Features
1. Parameter-based operation
2. Carryover state management
3. Multi-reservoir coordination
4. Time series data processing
5. Debug and diagnostic capabilities