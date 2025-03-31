# RESJ Documentation

This folder contains comprehensive documentation for the RESJ (Reservoir System Java) model.

## Documentation Structure

### System Overview and Architecture
- [01_SystemOverview.md](01_SystemOverview.md) - High-level overview of the system
- [02_DataFlowDiagram.md](02_DataFlowDiagram.md) - Data flow within the system
- [03_ComponentDiagram.md](03_ComponentDiagram.md) - Component architecture
- [04_SequenceDiagram.md](04_SequenceDiagram.md) - Sequence of operations
- [05_DependenciesAndStructure.md](05_DependenciesAndStructure.md) - Code dependencies and structure
- [system_topology.md](system_topology.md) - Detailed system topology
- [technical_diagrams.md](technical_diagrams.md) - Technical diagrams and illustrations

### Technical Implementation
- [08_TechnicalImplementation.md](08_TechnicalImplementation.md) - Core technical implementation details
- [technical_implementation.md](technical_implementation.md) - Additional implementation details
- [sub_timestep_calculations.md](sub_timestep_calculations.md) - Sub-timestep calculation methodology

### Reservoir Operations
- [06_ReservoirOperations.md](06_ReservoirOperations.md) - Overview of reservoir operations
- [07_OperationalConstraints.md](07_OperationalConstraints.md) - Operational constraints
- [reservoir_class.md](reservoir_class.md) - Reservoir class documentation
- [operating_rules_and_timeseries.md](operating_rules_and_timeseries.md) - Operating rules and time series

### Method Documentation
- [operation_priorities.md](operation_priorities.md) - Comprehensive operation method priorities
- [method_priorities.md](method_priorities.md) - Method execution priority structure
- [priorityOrder.md](priorityOrder.md) - Priority order in reservoir operations
- [SetElevation.md](SetElevation.md) - SetElevation method documentation
- [SetRelease.md](SetRelease.md) - SetRelease method documentation
- [SetWithdraw.md](SetWithdraw.md) - SetWithdraw method documentation
- [rbf_release_classes.md](rbf_release_classes.md) - RBF release classes documentation
- [adjust_class.md](adjust_class.md) - Adjust class documentation
- [balance.md](balance.md) - Balance method documentation

### WaterPump Documentation
- [waterpump.md](waterpump.md) - Comprehensive WaterPump class documentation
- [WaterPump_README.md](WaterPump_README.md) - WaterPump quick reference guide
- [WaterPump_WaterBalance.md](WaterPump_WaterBalance.md) - WaterPump water balance implementation
- [WaterPump_Component_Design.md](WaterPump_Component_Design.md) - WaterPump component design

### Performance Metrics
- [02_RMSE.md](02_RMSE.md) - RMSE metric documentation
- [03_Reliability.md](03_Reliability.md) - Reliability metric documentation
- [05_PerformanceMetricParameters.md](05_PerformanceMetricParameters.md) - Performance metric parameters

### Model Comparison and Optimization
- [model_comparison.md](model_comparison.md) - Model comparison methodology
- [reservoir_system_models.md](reservoir_system_models.md) - Reservoir system models overview
- [optimization_setup_guide.md](optimization_setup_guide.md) - Optimization setup guide

## Documentation Conventions

1. **Numbered Files**: Files with numeric prefixes (e.g., 01_SystemOverview.md) follow a sequential reading order for new users.

2. **Topic-Specific Files**: Files without numeric prefixes provide detailed information on specific topics.

3. **Cross-References**: Documentation files reference each other where appropriate to guide readers to related information.

## Updating Documentation

When updating documentation:

1. Ensure all code changes are reflected in the relevant documentation files
2. Update the README.md if new documentation files are added
3. Maintain cross-references between related documentation files
4. Follow the established formatting and organization conventions

## Recent Updates

- March 31, 2025: Added comprehensive WaterPump documentation
- March 25, 2025: Updated reservoir class and sub-timestep calculations documentation
- March 21, 2025: Added operation priorities and method documentation
