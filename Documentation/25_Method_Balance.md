# Balance Class Documentation

## Overview
The Balance class is a specialized ReservoirMethod implementation that manages water storage balancing across multiple connected reservoirs. It provides functionality to maintain desired storage levels across a reservoir system using either volume-based or percentage-based balancing approaches.

## Class Structure
```cpp
class Balance : public ReservoirMethod {
    // Methods for construction and initialization
    Balance(Reservoir* owner);                    // Constructor
    Balance(const Balance& meth, Reservoir* owner); // Copy constructor
    ~Balance();                                     // Destructor
    int initialize();                              // Initialize data members
    int construct(char** re_list, int n_items);    // Construct from configuration
    Balance* copy(Component* owner);                // Create a copy

    // Core operational methods
    int solveMethod(TSDate& cur_date, int isPrimarySolution, double** group_val = NULL);
    int print(FILE*);                              // Print object information
    int freeDataSpace();                           // Free dynamic memory
};
```

## Key Features

### 1. Balancing Modes
The class supports two primary modes of operation:
- **Volume Mode (VOLUME)**: Balances absolute storage volumes across reservoirs
- **Percent Mode (PERCENT)**: Balances storage as percentages of available capacity

### 2. Storage Management
- Maintains upper and lower storage bounds for each reservoir
- Tracks minimum and maximum release rates
- Manages owner reservoir position within the system
- Handles multiple downstream reservoir relationships

### 3. Core Parameters
```cpp
private:
    int _bal_mode;      // VOLUME or PERCENT mode
    int _n_res;         // Number of downstream reservoirs to balance
    int _owner_pos;     // Position of owner reservoir
    double* _lower_stor; // Lower storage bounds array
    double* _upper_stor; // Upper storage bounds array
    double* _min_rel;    // Minimum release rates
    double* _max_rel;    // Maximum release rates
    double _ace;        // Attenuation Coefficient for Evacuation
    double _totBalStor; // Total balancing storage
    Reservoir** _balance_res; // Array of reservoir pointers
```

## Operational Details

### 1. Storage Volume Balancing
In VOLUME mode:
- Calculates available free storage across all reservoirs
- Determines average storage distribution
- Adjusts releases to achieve balanced storage state

### 2. Percentage-Based Balancing
In PERCENT mode:
- Calculates used balancing storage percentage
- Distributes storage proportionally across reservoirs
- Maintains relative storage levels within bounds

### 3. Release Calculation
The release calculation process:
1. Determines target storage based on balancing mode
2. Calculates preliminary release value
3. Applies anti-oscillation adjustments
4. Enforces minimum/maximum release constraints

### 4. Attenuation Control
The Attenuation Coefficient for Evacuation (ACE):
- Controls rate of storage adjustment
- Reduces system oscillation
- Recommended to be ≤ 1.0 for optimal operation

## Usage Example

```cpp
// Creating a Balance method for a reservoir
Balance* balanceMethod = new Balance(reservoirPtr);

// Configuring the balance method
char** configLines;  // Configuration parameters
int numLines;        // Number of configuration lines
balanceMethod->construct(configLines, numLines);

// Solving for a specific date
TSDate currentDate;
balanceMethod->solveMethod(currentDate, true);
```

## Safety Features

1. **Storage Bounds Validation**
   - Ensures storage limits are within reservoir capacity
   - Validates minimum/maximum release constraints
   - Prevents invalid storage targets

2. **Release Rate Control**
   - Enforces minimum release requirements
   - Caps maximum release rates
   - Handles zero-release conditions

3. **Oscillation Prevention**
   - Uses ACE parameter for smooth transitions
   - Implements anti-oscillation algorithms
   - Balances target achievement with stability

## Error Handling
The class includes comprehensive error checking:
- Parameter validation during construction
- Runtime bounds checking
- Invalid configuration detection
- Missing data handling

## Dependencies
- Requires ReservoirMethod base class
- Uses TSDate for temporal operations
- Depends on Reservoir class for storage operations

## Best Practices

1. **Configuration**
   - Always specify balancing mode (VOLUME/PERCENT)
   - Define appropriate storage bounds
   - Set reasonable min/max release rates
   - Use ACE ≤ 1.0 to prevent oscillation

2. **Operation**
   - Monitor storage distribution regularly
   - Validate release calculations
   - Check for oscillation patterns
   - Maintain proper initialization

3. **Maintenance**
   - Regular validation of storage bounds
   - Monitor system performance
   - Update parameters as needed
   - Document configuration changes