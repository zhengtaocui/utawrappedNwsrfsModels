# Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as RESJ Main
    participant Input as InputProcessor
    participant Params as ParameterProcessor
    participant State as StateManager
    participant Exec as Executor
    participant Output as OutputManager

    Main->>Input: Read Time Series
    Main->>Params: Read Parameters
    Params-->>Main: Return PO Array
    
    alt Parameters Changed
        Main->>State: Read Previous States
        Main->>State: Perform Carryover Transfer
        State-->>Main: Updated CO Array
    else No Change
        Main->>State: Read Current States
        State-->>Main: Current CO Array
    end

    Main->>Exec: Execute RESJ Operation
    Exec->>Exec: Process Time Series
    Exec->>Output: Write Results
    Exec->>Output: Save States
    Output-->>Main: Operation Complete
```

## Operation Sequence

### 1. Initialization Phase
- System startup
- Command line argument processing
- Debug level configuration

### 2. Input Processing Phase
- Time series data loading
- Parameter file reading
- State information retrieval

### 3. State Management Phase
- Parameter comparison
- Carryover state handling
- State transfer if needed

### 4. Execution Phase
- Time series processing
- Reservoir operations
- State updates

### 5. Output Phase
- Results writing
- State persistence
- Diagnostic logging

## Critical Paths

### Normal Operation Path
1. Load inputs
2. Process parameters
3. Execute operations 
4. Save results

### Parameter Change Path
1. Load inputs
2. Compare parameters
3. Transfer carryover
4. Execute operations
5. Save results