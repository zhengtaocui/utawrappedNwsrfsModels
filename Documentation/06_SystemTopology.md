# Reservoir System Topology

## System Overview
```mermaid
graph TB
    PCT[Proctor Reservoir PCT] --> PCT_TO_HML
    PCT_TO_HML[PCT to HML Reach] --> HML_TO_GAS[HML to GAS Reach]
    HML_TO_GAS --> GAS_TO_BLN[GAS to BLN Reach]
    GAS_TO_BLN --> BLN_INFLOW[BLN Inflow Node]
    PIC_TO_BLN[PIC to BLN Reach] --> BLN_INFLOW
    BLN_INFLOW --> BLN[Belton Reservoir BLN]
    GGL[Georgetown Reservoir GGL] --> GGL_TO_GNG[GGL to GNG Reach]
    GGL_TO_GNG --> GNG_INFLOW[GNG Inflow Node]
    GNG_INFLOW --> GNG[Granger Reservoir GNG]
    STI[Stillhouse Reservoir STI]
```

## Reservoir Details

### 1. Proctor Reservoir (PCT)
* Input Timeseries:
  - PCT_POOL (Pool elevation)
  - PCT_RELEASE (Releases)
  - PCT_INFLOW (Computed inflows)
  - PCT_RAIN (Rainfall)
  - PCT_EVAP (Evaporation)
* Operating Rules:
  - SETWITHDRAW NEG_INFLOW
  - LOOKUP3 NORMAL
  - LOOKUP3 CAPACITY
  - SPILLWAY
  - SETMAX FINAL
  - Minimum Pool: 1133.5
  - Uses anti-oscillation control

### 2. Belton Reservoir (BLN)
* Input Timeseries:
  - BLN_POOL (Pool elevation)
  - BLN_RELEASE (Releases)
  - BLN_CPINFL (Computed inflows)
  - BLN_LOCAL (Local inflows)
  - BLN_RAIN/BLN_EVAP
* Operating Rules:
  - LOOKUP3 NORMAL
  - LOOKUP3 LRI_CAPACITY (62.1% LRIT2 storage)
  - LOOKUP3 CMN_CAPACITY (52.9% CMNT2 contribution)
  - LOOKUP3 TOT_CAPACITY
  - SPILLWAY
  - Minimum Pool: 485.0

### 3. Stillhouse Reservoir (STI)
* Input Timeseries:
  - STI_POOL (Pool elevation)
  - STI_RELEASE (Releases)
  - STI_INFLOW (Inflows)
  - STI_RAIN/STI_EVAP
* Operating Rules:
  - LOOKUP3 NORMAL
  - LOOKUP3 LRI_CAPACITY (37.9% LRIT2 storage)
  - LOOKUP3 CMN_CAPACITY (32.3% CMNT2 contribution)
  - LOOKUP3 TOT_CAPACITY
  - SPILLWAY
  - Minimum Pool: 505.0

### 4. Georgetown Reservoir (GGL)
* Input Timeseries:
  - GGL_POOL (Pool elevation)
  - GGL_RELEASE (Releases)
  - GGL_INFLOW (Inflows)
  - GGL_DIVERSN (Diversions)
  - GGL_RAIN/GGL_EVAP
* Operating Rules:
  - LOOKUP3 SLOW_UP
  - LOOKUP3 FIRST_GO
  - LOOKUP3 KEEP_IT_UP
  - LOOKUP3 MORETHANINFL
  - SPILLWAY
  - Minimum Pool: 708.0

### 5. Granger Reservoir (GNG)
* Input Timeseries:
  - GNG_POOL (Pool elevation)
  - GNG_RELEASE (Releases)
  - GNG_CPINFL (Computed inflows)
  - GNG_LOCAL (Local inflows)
  - GNG_DIVERSN (Diversions)
  - GNG_RAIN/GNG_EVAP
* Operating Rules:
  - LOOKUP3 NORMAL
  - LOOKUP3 CMN_CAPACITY (14.8% CMNT2 contribution)
  - LOOKUP3 REL_AND_REAL
  - LOOKUP3 TOT_CAPACITY
  - LOOKUP3 START_UP
  - SPILLWAY
  - Minimum Pool: 466.0

## System-wide Control Points

### Flow Coordination Nodes
1. LRIT2_CAPAC:
   - Controls channel capacity for BLN and STI
   - Modifies capacity based on pool elevations

2. SYS_PERCENTF:
   - Tracks overall system percent full
   - Used for coordinated operations

### Index Nodes
* BLN_INDEX/STI_INDEX/GGL_INDEX/GNG_INDEX:
  - Track individual reservoir fullness
  - Range: 0-200 (100 = average system fullness)

### Local Flow Nodes
* HMLT2_LOCAL
* GAST2_LOCAL
* LRIT2_LOCAL
* RSAT2_LOCAL
* CMNT2_LOCAL

## Operating Priorities
1. Minimum Pool Protection
2. Flood Control
3. Channel Capacity
4. Water Supply
5. Environmental Flows

## Flow Routing
```mermaid
graph LR
    PCT --> |HMLT2_LAGK| HML
    HML --> |GAST2_LAGK| GAS
    GAS --> |BLNT2_LAGK| BLN
    GGL --> |GNGT2_LAGK| GNG
```

## Operational Coordination
* BLN + STI: Coordinated for LRIT2 control
* BLN + STI + GNG: Joint CMNT2 management
* System-wide index-based release decisions
* Anti-oscillation controls for stability