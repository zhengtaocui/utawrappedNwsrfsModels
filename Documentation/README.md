# RESJ Documentation

This folder contains comprehensive documentation for the RESJ (Reservoir System Java) model.

## Documentation Structure

### System Overview and Architecture
- [01_SystemOverview.md](01_SystemOverview.md) - High-level overview of the system
- [02_DataFlowDiagram.md](02_DataFlowDiagram.md) - Data flow within the system
- [03_ComponentDiagram.md](03_ComponentDiagram.md) - Component architecture
- [04_SequenceDiagram.md](04_SequenceDiagram.md) - Sequence of operations
- [05_DependenciesAndStructure.md](05_DependenciesAndStructure.md) - Code dependencies and structure
- [Concept_SystemTopology.md](Concept_SystemTopology.md) - Detailed system topology
- [Concept_TechnicalDiagrams.md](Concept_TechnicalDiagrams.md) - Technical diagrams and illustrations

### Technical Implementation
- [08_TechnicalImplementation.md](08_TechnicalImplementation.md) - Core technical implementation details
- [Concept_TechnicalImplementation.md](Concept_TechnicalImplementation.md) - Additional implementation details
- [Concept_SubTimestepCalculations.md](Concept_SubTimestepCalculations.md) - Sub-timestep calculation methodology

### Reservoir Operations
- [06_ReservoirOperations.md](06_ReservoirOperations.md) - Overview of reservoir operations
- [07_OperationalConstraints.md](07_OperationalConstraints.md) - Operational constraints
- [Component_Reservoir.md](Component_Reservoir.md) - Reservoir class documentation
- [Concept_OperatingRulesAndTimeseries.md](Concept_OperatingRulesAndTimeseries.md) - Operating rules and time series

### Method Documentation
- [Concept_OperationPriorities.md](Concept_OperationPriorities.md) - Comprehensive operation method priorities
- [Concept_MethodPriorities.md](Concept_MethodPriorities.md) - Method execution priority structure
- [Concept_PriorityOrder.md](Concept_PriorityOrder.md) - Priority order in reservoir operations
- [Method_SetElevation.md](Method_SetElevation.md) - SetElevation method documentation
- [Method_SetRelease.md](Method_SetRelease.md) - SetRelease method documentation
- [Method_SetWithdraw.md](Method_SetWithdraw.md) - SetWithdraw method documentation
- [Method_RbfRelease.md](Method_RbfRelease.md) - RBF release classes documentation
- [Method_Adjust.md](Method_Adjust.md) - Adjust class documentation
- [Method_Balance.md](Method_Balance.md) - Balance method documentation

### WaterPump Documentation
- [Component_WaterPump.md](Component_WaterPump.md) - Comprehensive WaterPump class documentation
- [Component_WaterPump_QuickRef.md](Component_WaterPump_QuickRef.md) - WaterPump quick reference guide
- [Component_WaterPump_WaterBalance.md](Component_WaterPump_WaterBalance.md) - WaterPump water balance implementation
- [Component_WaterPump_Design.md](Component_WaterPump_Design.md) - WaterPump component design

### Performance Metrics
- [02_RMSE.md](02_RMSE.md) - RMSE metric documentation
- [03_Reliability.md](03_Reliability.md) - Reliability metric documentation
- [05_PerformanceMetricParameters.md](05_PerformanceMetricParameters.md) - Performance metric parameters

### Model Comparison and Optimization
- [Concept_ModelComparison.md](Concept_ModelComparison.md) - Model comparison methodology
- [Concept_ReservoirSystemModels.md](Concept_ReservoirSystemModels.md) - Reservoir system models overview
- [Guide_Optimization.md](Guide_Optimization.md) - Optimization setup guide

## Documentation Conventions

1. **Numbered Files**: Files with numeric prefixes (e.g., 01_SystemOverview.md) follow a sequential reading order for new users.

2. **Component Documentation**: Files prefixed with `Component_` document specific components in the system (e.g., `Component_Reservoir.md`).

3. **Method Documentation**: Files prefixed with `Method_` document specific methods in the system (e.g., `Method_SetElevation.md`).

4. **Concept Documentation**: Files prefixed with `Concept_` document general concepts and principles (e.g., `Concept_WaterBalance.md`).

5. **Guide Documentation**: Files prefixed with `Guide_` provide step-by-step instructions (e.g., `Guide_Optimization.md`).

6. **Cross-References**: Documentation files reference each other where appropriate to guide readers to related information.

## Updating Documentation

When updating documentation:

1. Ensure all code changes are reflected in the relevant documentation files
2. Update the README.md if new documentation files are added
3. Maintain cross-references between related documentation files
4. Follow the established formatting and organization conventions

## Recent Updates

- March 31, 2025: Added comprehensive WaterPump documentation and reorganized documentation with consistent naming scheme
- March 25, 2025: Updated reservoir class and sub-timestep calculations documentation
- March 21, 2025: Added operation priorities and method documentation
