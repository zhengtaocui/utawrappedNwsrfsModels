# Technical Diagrams - Reservoir Operations

## Class Hierarchy Diagram
```mermaid
classDiagram
    Component <|-- Reservoir
    ReservoirMethod <|-- SetElevation
    ReservoirMethod <|-- SetRelease 
    ReservoirMethod <|-- SetWithdraw
    ReservoirMethod <|-- SetRbfRelease
    ReservoirMethod <|-- SetFiroRbfRelease
    
    class Component {
        +solve()
        +finalize()
        +checkMethods()
    }
    
    class Reservoir {
        -pool_ts: HourTS
        -release_ts: HourTS
        -withdraw_ts: HourTS
        -storage_ts: HourTS
        -elev_stor_tbl: Table
        +finalizeSolution()
        +getTotalInflow()
        +setEndOfTimestepStates()
    }

    class ReservoirMethod {
        #owner: Reservoir*
        #mode: int
        #type: char[]
        #id: char[]
        +solveMethod()
        +construct()
    }

    class SetElevation {
        -elev_ctl: DistributedTS
        -pool_obs: HourTS*
        -n_blend_tbl: int
        -n_blend_ts: int
        -tbl_step: int
        -ts_step: int
    }

    class SetRelease {
        -release_ctl: DistributedTS[]
        -n_elev: int
        -elev: double[]
        -n_blend_tbl: int
        -n_blend_ts: int
    }

    class SetWithdraw {
        -withdraw_ctl: DistributedTS[]
        -n_elev: int
        -elev: double[]
        -n_blend_tbl: int
        -n_blend_ts: int
    }
```

## Sequence Diagram - Operation Priority Resolution
```mermaid
sequenceDiagram
    participant R as Reservoir
    participant SE as SetElevation
    participant SR as SetRelease
    participant SW as SetWithdraw
    
    R->>SE: solveMethod()
    SE-->>R: target_elevation
    R->>SR: solveMethod()
    SR-->>R: target_release
    R->>SW: solveMethod()
    SW-->>R: target_withdrawal
    
    R->>R: finalizeSolution()
    Note over R: Check minimum release
    Note over R: Adjust pool elevation
    Note over R: Reduce withdrawal if needed
    
    R->>R: Mass balance check
    R->>R: Update states
```

## Data Flow Diagram
```mermaid
flowchart TD
    subgraph InputData
        TS[Time Series Data]
        OBS[Observed Data]
        CONFIG[Configuration]
    end

    subgraph ReservoirSystem
        ELEV[SetElevation]
        REL[SetRelease]
        WITH[SetWithdraw]
        MASS[Mass Balance]
        STATE[State Variables]
    end

    subgraph OutputData
        POOL[Pool Elevation]
        RELEASE[Release]
        WITHDRAW[Withdrawal]
        STORAGE[Storage]
    end

    TS --> ELEV & REL & WITH
    OBS --> ELEV
    CONFIG --> ELEV & REL & WITH
    
    ELEV --> MASS
    REL --> MASS
    WITH --> MASS
    
    MASS --> STATE
    STATE --> POOL & RELEASE & WITHDRAW & STORAGE
```

## State Transition Diagram
```mermaid
stateDiagram-v2
    [*] --> Initial
    Initial --> MinRelCheck
    MinRelCheck --> ElevationAdjust
    ElevationAdjust --> WithdrawAdjust
    
    state MinRelCheck {
        [*] --> CheckMin
        CheckMin --> EnforceMin
        EnforceMin --> [*]
    }
    
    state ElevationAdjust {
        [*] --> CalcTarget
        CalcTarget --> BlendTS
        BlendTS --> BlendTBL
        BlendTBL --> [*]
    }
    
    state WithdrawAdjust {
        [*] --> CheckStorage
        CheckStorage --> ReduceWithdraw
        ReduceWithdraw --> [*]
    }
    
    WithdrawAdjust --> FinalState
    FinalState --> [*]
```

## Component Interaction Diagram
```mermaid
graph TD
    subgraph Reservoir Operations
        RES[Reservoir]
        ELEV[SetElevation Method]
        REL[SetRelease Method]
        WITH[SetWithdraw Method]
        
        RES --> ELEV
        RES --> REL
        RES --> WITH
        
        ELEV -->|Target Elevation| RES
        REL -->|Release Rate| RES
        WITH -->|Withdrawal Rate| RES
    end
    
    subgraph Data Storage
        TS[Time Series]
        STOR[Storage Tables]
        STATE[State Variables]
        
        TS --> RES
        STOR --> RES
        RES --> STATE
    end
    
    subgraph Constraints
        MIN[Minimum Release]
        MAX[Maximum Storage]
        PHYS[Physical Constraints]
        
        MIN --> RES
        MAX --> RES
        PHYS --> RES
    end
```

## Priority Resolution Flow
```mermaid
flowchart TD
    START[Start Timestep] --> METHODS[Execute Methods]
    
    subgraph METHODS[Method Execution]
        E[SetElevation]
        R[SetRelease]
        W[SetWithdraw]
        
        E --> R --> W
    end
    
    METHODS --> CHECK{Check Constraints}
    
    CHECK -->|Violation| ADJUST[Adjust Operations]
    CHECK -->|No Violation| FINAL[Finalize Solution]
    
    subgraph ADJUST[Adjustment Process]
        direction_TB
        MIN[Enforce Min Release]
        POOL[Adjust Pool Level]
        WITH[Reduce Withdrawal]
        
        MIN --> POOL --> WITH
    end
    
    ADJUST --> FINAL
    FINAL --> NEXT[Next Timestep]
```

## Key Components and Relations

1. **Class Hierarchy**
   - Shows inheritance relationships between components
   - Illustrates method overriding patterns
   - Identifies key attributes and methods

2. **Sequence Flows** 
   - Details operation priority resolution
   - Shows method execution order
   - Illustrates constraint checking process

3. **Data Flows**
   - Maps input data sources
   - Shows data transformation paths
   - Identifies key state variables

4. **State Transitions**
   - Illustrates operational modes
   - Shows adjustment processes
   - Maps decision points

5. **Component Interactions**
   - Shows system boundaries
   - Identifies external constraints
   - Maps data dependencies

## Usage Notes

1. The diagrams should be used together to understand:
   - Class structure and relationships
   - Runtime behavior and sequencing
   - Data flow and transformations
   - State management and transitions

2. Key concepts illustrated:
   - Priority-based operation resolution
   - Constraint satisfaction process
   - Data flow and state management
   - Component interactions and dependencies

3. Implementation considerations:
   - Method execution order matters
   - State must be managed carefully
   - Constraints must be checked at each step
   - Data consistency must be maintained