# Data Flow Diagram

```mermaid
graph TD
    subgraph Inputs
        TS[ts.txt]
        PARAMS[params.txt]
        STATES[statesI.txt]
        PREV[Previous Params]
    end

    subgraph Processing
        MAIN[RESJ Main]
        PIN[Parameter Input PIN58]
        CO[Carryover Transfer]
        EX[Execute EX58]
    end

    subgraph DataArrays
        PO[PO Array]
        D[D Array]
        CO_ARR[CO Array]
    end

    subgraph Outputs
        OUT_TS[output.txt]
        OUT_STATES[statesO.txt]
        DIAG[diag.txt]
    end

    %% Input Flow
    TS --> MAIN
    PARAMS --> PIN
    STATES --> MAIN
    PREV --> CO

    %% Processing Flow
    MAIN --> PIN
    PIN --> PO
    PIN --> CO_ARR
    CO --> CO_ARR
    
    %% Data Array Usage
    PO --> EX
    D --> EX
    CO_ARR --> EX

    %% Output Flow
    EX --> OUT_TS
    EX --> OUT_STATES
    MAIN --> DIAG
```

## Data Flow Description

### Input Stage
1. **Time Series (ts.txt)**
   - Contains raw time series data
   - Includes reservoir measurements and observations

2. **Parameters (params.txt)**
   - Configuration parameters
   - Operation settings

3. **Initial States (statesI.txt)**
   - Current reservoir states
   - System initialization data

### Processing Stage
1. **Parameter Processing**
   - PIN58 routine processes parameters
   - Populates PO and CO arrays

2. **Carryover Management**
   - Handles state transitions
   - Manages parameter changes

3. **Main Execution (EX58)**
   - Core reservoir operations
   - Time series processing
   - State updates

### Output Stage
1. **Results (output.txt)**
   - Processed time series
   - Operation results

2. **State Persistence (statesO.txt)**
   - Updated system states
   - Carryover information

3. **Diagnostics (diag.txt)**
   - Debug information
   - Performance metrics