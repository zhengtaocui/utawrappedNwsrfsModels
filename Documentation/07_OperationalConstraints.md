# Reservoir Operational Constraints and Boundaries

## Boundary Conditions

### 1. Physical Boundaries
- **Pool Elevation Boundaries**
  - Defined in `bounds_setElevation.csv`
  - Maximum safe pool elevation
  - Minimum operating level
  - Emergency spillway elevation

- **Release Boundaries**
  - Defined in `bounds_release.csv`
  - Maximum release capacity
  - Minimum environmental flow
  - Gate operation limits

- **Withdrawal Limits**
  - Defined in `bounds_withdrawal.csv`
  - Maximum withdrawal rates
  - Seasonal allocation limits
  - Pumping capacity constraints

### 2. Operational Rules for Joint Reservoir System

#### Proctor Reservoir (PCT)
- Primary flood control reservoir
- Release priorities:
  1. Flood control releases
  2. Environmental flow maintenance
  3. Water supply operations

#### Belton Reservoir (BLN)
- Multi-purpose reservoir
- Operational focus:
  1. Water supply storage
  2. Flood damage reduction
  3. Environmental flow maintenance

#### Stillhouse Hollow Reservoir (STI)
- Water conservation focus
- Key operations:
  1. Water supply management
  2. Recreation level maintenance
  3. Downstream flow regulation

#### Georgetown Reservoir (GGL)
- Urban water supply reservoir
- Primary functions:
  1. Municipal water supply
  2. Recreation support
  3. Environmental flow maintenance

#### Granger Reservoir (GNG)
- Flood control and water supply
- Operation sequence:
  1. Flood damage reduction
  2. Water conservation
  3. Environmental requirements

## Operational Dependencies

### 1. System-wide Integration
- Cascade effects management
- Inter-reservoir coordination
- System percent full tracking (SYS_PERCENTF)

### 2. Environmental Considerations
- Rainfall impact assessment
- Evaporation loss management
- Minimum flow maintenance

### 3. Index-based Operations
```text
Indices tracked for operational decisions:
- BLN_INDEX: Belton system status
- STI_INDEX: Stillhouse system status
- GGL_INDEX: Georgetown system status
- GNG_INDEX: Granger system status
- SYS_PERCENTF: Overall system capacity
```

## Operational Tables and References

### 1. Lookup Tables
- Release tables
- Storage curves
- Rating tables

### 2. Operational Matrices
- Release decision matrix
- Storage allocation matrix
- Priority operation matrix

## Safety and Emergency Operations

### 1. Flood Control Protocol
- Maximum release thresholds
- Emergency spillway operations
- Downstream impact management

### 2. Drought Management
- Conservation triggers
- Priority allocation rules
- Emergency water supply operations

### 3. System Protection
- Infrastructure safety limits
- Operational safety bounds
- Emergency response triggers