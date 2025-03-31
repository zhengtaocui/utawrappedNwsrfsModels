# Operating Rules and Timeseries Analysis

## Overview
This document explains how each reservoir is controlled and what data is used to make operational decisions. Think of this as a "recipe book" for how each reservoir responds to different situations.

## Key Concepts in Plain Language
- **Timeseries**: These are like diaries of measurements - they track things like water levels, rainfall, and how much water is flowing in or out over time
- **Operating Rules**: Think of these as "if-then" instructions - "if the water level is high and rain is coming, then release water"
- **Set Operations**: These are like mathematical formulas that combine different rules to make final decisions
- **Lookup Tables**: These are like reference charts that tell the reservoir how to respond to different situations

## 1. Proctor Reservoir (PCT)

### In Simple Terms
Proctor is the upstream-most reservoir, acting like the first line of defense for flood control. It manages water based on:
- How full it is compared to other reservoirs
- How much rain is coming in
- How much water downstream areas can handle
- Basic needs like water supply and evaporation

### Input Timeseries
- PCT_POOL: Water level measurements
- PCT_RELEASE: How much water is being let out
- PCT_INFLOW: How much water is flowing in
- PCT_RAIN: Rainfall measurements
- PCT_EVAP: How much water is evaporating

### Set Operations
```
SETSUM PCT NEG_N_EVAP
  - Components:
  - SETWITHDRAW PCT NEG_INFLOW
  - LOOKUP3 PCT EVAP

SETMIN PCT CAPACITIESA
  - Components:
  - LOOKUP3 PCT NORMAL
  - LOOKUP3 PCT CAPACITY

SETMAX PCT FINAL
  - Components:
  - SETMIN PCT CAPACITIESA
  - SPILLWAY PCT SPILL
```

### Operating Rules
1. NEG_INFLOW (SETWITHDRAW)
   - Uses monthly withdrawal schedule
2. NORMAL (LOOKUP3)
   - Uses PCT_INDEX for column values
   - Uses PCT.STARTINGPOOL for row values
3. CAPACITY (LOOKUP3)
   - Uses GAST2_LOCAL timeseries
4. SPILL (SPILLWAY)
   - Based on elevation-spill table

## 2. Belton Reservoir (BLN)

### In Simple Terms
Belton is the main flood control reservoir, handling about 62% of the flood storage for the LRIT2 control point. It's like the system's heavy lifter, with complex rules that consider:
- Its own fullness
- How full other reservoirs are
- How much water the downstream channels can handle
- Local rainfall and runoff

### Input Timeseries
- BLN_POOL: Water level readings
- BLN_RELEASE: Outflow measurements
- BLN_CPINFL: Water flowing in from upstream
- BLN_LOCAL: Local water additions
- BLN_RAIN/BLN_EVAP: Weather effects

### Set Operations
```
SETSUM BLN NEGINFW_EVAP
  - Components:
  - SETWITHDRAW BLN NEG_INFLOW
  - LOOKUP3 BLN EVAP

SETMIN BLN CAPACITIESB
  - Components:
  - LOOKUP3 BLN NORMAL
  - LOOKUP3 BLN LRI_CAPACITY
  - LOOKUP3 BLN CMN_CAPACITY
  - LOOKUP3 BLN TOT_CAPACITY

SETMAX BLN FINAL
  - Components:
  - SETMIN BLN CAPACITIESB
  - SPILLWAY BLN SPILL
```

### Operating Rules
1. NORMAL (LOOKUP3)
   - Uses BLN_INDEX
   - Based on pool elevation
2. LRI_CAPACITY (LOOKUP3)
   - Uses BLN_INDEX_2
   - Uses LRIT2_CAPAC and LRIT2_LOC difference
3. CMN_CAPACITY (LOOKUP3)
   - Uses CMNLRIRMA timeseries
   - Uses BLN_INDEX_3
4. TOT_CAPACITY (LOOKUP3)
   - Uses SHUT_OFF state
5. SPILL (SPILLWAY)
   - Based on elevation-spill table

## 3. Stillhouse Reservoir (STI)

### In Simple Terms
Stillhouse works as a partner to Belton, handling about 38% of flood control. Think of it as the backup quarterback - important but not the primary decision maker. It pays attention to:
- Its share of flood control
- Coordination with Belton
- Local water needs
- System-wide balance

### Input Timeseries
- STI_POOL: Water level tracking
- STI_RELEASE: Water release records
- STI_INFLOW: Incoming water flow
- STI_RAIN/STI_EVAP: Weather impacts

### Set Operations
```
SETSUM STI NEGINFW_EVAP
  - Components:
  - SETWITHDRAW STI NEG_INFLOW
  - LOOKUP3 STI EVAP

SETMIN STI CAPACITIESC
  - Components:
  - LOOKUP3 STI LRI_CAPACITY
  - LOOKUP3 STI CMN_CAPACITY
  - LOOKUP3 STI TOT_CAPACITY
  - LOOKUP3 STI NORMAL

SETMAX STI FINAL
  - Components:
  - SETMIN STI CAPACITIESC
  - SPILLWAY STI SPILL
```

### Operating Rules
1. NORMAL (LOOKUP3)
   - Uses STI_INDEX
2. LRI_CAPACITY (LOOKUP3)
   - Uses STI_INDEX_2
3. CMN_CAPACITY (LOOKUP3)
   - Uses CMNLRIRMA timeseries
   - Uses STI_INDEX_3
4. TOT_CAPACITY (LOOKUP3)
   - Uses SHUT_OFF state
5. SPILL (SPILLWAY)
   - Based on elevation-spill table

## 4. Georgetown Reservoir (GGL)

### In Simple Terms
Georgetown is like a careful manager, focusing on steady, controlled operations. It has special rules for:
- Gradually increasing releases (SLOW_UP)
- Maintaining consistent flows
- Managing local water supply
- Coordinating with Granger downstream

### Input Timeseries
- GGL_POOL: Water level data
- GGL_RELEASE: Release tracking
- GGL_INFLOW: Incoming water
- GGL_DIVERSN: Water taken for local use
- GGL_RAIN/GGL_EVAP: Weather factors

### Set Operations
```
SETSUM GGL NEG_N_EVAP
  - Components:
  - SETWITHDRAW GGL NEG_INFLOW
  - SETWITHDRAW GGL DIVERSION
  - LOOKUP3 GGL EVAP

SETMIN GGL CAPACITIES
  - Components:
  - LOOKUP3 GGL NORMAL
  - LOOKUP3 GGL TOT_CAPACITY
  - LOOKUP3 GGL GNG_NORMAL
  - LOOKUP3 GGL GNG_CMN_CAP
  - LOOKUP3 GGL GNG_TOT_CAP

SETMAX GGL FINAL
  - Components:
  - SETMIN GGL CAPACITIES
  - SPILLWAY GGL SPILL
```

### Operating Rules
1. SLOW_UP (LOOKUP3)
   - Uses starting release and pool
2. FIRST_GO (LOOKUP3)
   - Uses GGL_INDEX
3. KEEP_IT_UP (LOOKUP3)
   - Uses starting release and pool
4. MORETHANINFL (LOOKUP3)
   - Uses inflow conditions
5. SPILL (SPILLWAY)
   - Based on elevation-spill table

## 5. Granger Reservoir (GNG)

### In Simple Terms
Granger is the downstream coordinator, managing about 15% of the system's flood control while balancing local needs. It's like a traffic controller, managing:
- Local water supply needs
- Downstream flood risks
- Coordination with upstream reservoirs
- Special operational curves

### Input Timeseries
- GNG_POOL: Water level monitoring
- GNG_RELEASE: Outflow tracking
- GNG_CPINFL: Upstream water arrival
- GNG_LOCAL: Local water additions
- GNG_DIVERSN: Local water use
- GNG_RAIN/GNG_EVAP: Weather effects

### Set Operations
```
SETSUM GNG NEG_N_EVAP
  - Components:
  - SETWITHDRAW GNG DIVERSION
  - LOOKUP3 GNG EVAP

SETMIN GNG CAPACITIES
  - Components:
  - LOOKUP3 GNG START_UP
  - LOOKUP3 GNG NORMAL
  - LOOKUP3 GNG CMN_CAPACITY
  - LOOKUP3 GNG TOT_CAPACITY
  - LOOKUP3 GNG REL_AND_REAL
  - SETELEVATION GNG GUIDE_CURVE

SETMAX GNG FINAL
  - Components:
  - SETMIN GNG CAPACITIES
  - SPILLWAY GNG SPILL
```

### Operating Rules
1. NORMAL (LOOKUP3)
   - Uses GNG_INDEX
2. CMN_CAPACITY (LOOKUP3)
   - Uses GNG_INDEX_3
3. REL_AND_REAL (LOOKUP3)
   - Uses GNG_INDEX_3
4. TOT_CAPACITY (LOOKUP3)
   - Uses SHUT_OFF state
5. START_UP (LOOKUP3)
   - Uses TOTAL_LOCAL timeseries
6. SPILL (SPILLWAY)
   - Based on elevation-spill table

## System-Wide Control Points

### Layman's Explanation
Think of control points as checkpoints in a race - they're specific locations where we measure how the whole system is performing. They help answer questions like:
- Is there too much water coming downstream?
- Are the reservoirs working together effectively?
- Do we need to adjust operations?

### Flow Coordination
- Like traffic lights for water, these rules help manage how water moves through the system
- Each reservoir must "wait its turn" based on downstream conditions
- The system can speed up or slow down releases based on these checkpoints

### Index Calculations
These are like report cards for each reservoir:
- 100 means the reservoir is at the system average
- Above 100 means more full than average
- Below 100 means less full than average
- Helps decide which reservoirs should release or hold water

## How It All Works Together

### The Big Picture
1. **Information Gathering**
   - Each reservoir constantly monitors its water level
   - Weather data comes in regularly
   - Downstream conditions are checked

2. **Decision Making**
   - Each reservoir first checks its own situation
   - Then looks at what other reservoirs are doing
   - Considers downstream impacts
   - Makes adjustments based on all these factors

3. **Coordination**
   - Reservoirs "talk" to each other through the index system
   - They share the work of flood control
   - They balance between local needs and system-wide goals

4. **Safety Checks**
   - Multiple layers of rules prevent problems
   - System can override normal operations for emergencies
   - Built-in safeguards protect against extreme conditions

This complex system works like a well-orchestrated team, with each reservoir playing its part while keeping an eye on the overall goal of flood control and water supply management.