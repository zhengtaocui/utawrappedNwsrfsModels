# Dependencies and File Structure

## System Dependencies

### Core Dependencies
1. **Language Dependencies**
   - C/C++ Runtime
   - FORTRAN Runtime (for legacy components)
   - Java Runtime Environment (for external interface)

2. **Library Dependencies**
   - Standard C Library
   - FORTRAN Mathematical Libraries
   - File I/O Libraries

### Build Dependencies
```
RESJ System
├── Compiler Requirements
│   ├── C/C++ Compiler
│   ├── FORTRAN Compiler
│   └── Java Compiler (JDK)
└── Build Tools
    ├── Make
    └── CMake (optional)
```

## File Structure

### Source Files
```
src/
├── resj_main.c        # Main program entry
├── resj_main.h        # Main header declarations
├── timeseries.c       # Time series handling
├── parameters.c       # Parameter processing
├── states.c          # State management
└── execute.c         # Execution module
```

### Input/Output Files
```
data/
├── Input
│   ├── ts.txt           # Time series data
│   ├── params.txt       # Parameters
│   └── statesI.txt      # Input states
└── Output
    ├── output.txt       # Results
    ├── statesO.txt      # Output states
    └── diag.txt         # Diagnostics
```

## Data Structures

### Core Data Types
1. **TimeSeries Structure**
```c
typedef struct {
    float *value;        // Array of time series values
    int length;          // Length of series
    int timeStep;        // Time step in hours
} TimeSeries;
```

2. **Parameter Arrays**
```c
float POarray[MAXPARRAY];  // Parameter operations array
float COarray[MAXCARRAY];  // Carryover operations array
float Darray[];            // Data array for time series
```

### Memory Requirements

1. **Static Allocations**
- MAXPARRAY size: Configurable parameter array size
- MAXCARRAY size: Configurable carryover array size
- Fixed buffer sizes for IDs and types

2. **Dynamic Allocations**
- Time series data arrays
- Input/output buffers
- Temporary processing buffers

## Integration Points

### External Interfaces
1. **Java Integration**
   - Command line argument processing
   - Parameter passing
   - Result retrieval

2. **File System Interface**
   - Input file reading
   - Output file writing
   - State persistence

3. **FORTRAN Integration**
   - Mathematical operations
   - Legacy computations
   - Numerical processing