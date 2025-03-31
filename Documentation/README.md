# RESJ Documentation

This folder contains comprehensive documentation for the RESJ (Reservoir System Java) model.

## Documentation Structure

### System Overview and Architecture (00-09)
- [01_SystemOverview.md](01_SystemOverview.md) - High-level overview of the system
- [02_DataFlowDiagram.md](02_DataFlowDiagram.md) - Data flow within the system
- [03_ComponentDiagram.md](03_ComponentDiagram.md) - Component architecture
- [04_SequenceDiagram.md](04_SequenceDiagram.md) - Sequence of operations
- [05_DependenciesAndStructure.md](05_DependenciesAndStructure.md) - Code dependencies and structure
- [06_SystemTopology.md](06_SystemTopology.md) - Detailed system topology
- [07_TechnicalDiagrams.md](07_TechnicalDiagrams.md) - Technical diagrams and illustrations
- [08_TechnicalImplementation.md](08_TechnicalImplementation.md) - Core technical implementation details
- [09_TechnicalImplementationDetails.md](09_TechnicalImplementationDetails.md) - Additional implementation details

### Components (10-19)
- [10_Component_Reservoir.md](10_Component_Reservoir.md) - Reservoir class documentation
- [11_Component_WaterPump.md](11_Component_WaterPump.md) - Comprehensive WaterPump class documentation
- [12_Component_WaterPump_Design.md](12_Component_WaterPump_Design.md) - WaterPump component design
- [13_Component_WaterPump_QuickRef.md](13_Component_WaterPump_QuickRef.md) - WaterPump quick reference guide
- [14_Component_WaterPump_WaterBalance.md](14_Component_WaterPump_WaterBalance.md) - WaterPump water balance implementation

### Methods (20-29)
- [20_Method_SetElevation.md](20_Method_SetElevation.md) - SetElevation method documentation
- [21_Method_SetRelease.md](21_Method_SetRelease.md) - SetRelease method documentation
- [22_Method_SetWithdraw.md](22_Method_SetWithdraw.md) - SetWithdraw method documentation
- [23_Method_RbfRelease.md](23_Method_RbfRelease.md) - RBF release classes documentation
- [24_Method_Adjust.md](24_Method_Adjust.md) - Adjust class documentation
- [25_Method_Balance.md](25_Method_Balance.md) - Balance method documentation
- [26_FactoryRegistry.md](26_FactoryRegistry.md) - Factory registry for method creation

### Concepts (30-39)
- [30_Concept_OperationPriorities.md](30_Concept_OperationPriorities.md) - Comprehensive operation method priorities
- [31_Concept_MethodPriorities.md](31_Concept_MethodPriorities.md) - Method execution priority structure
- [32_Concept_PriorityOrder.md](32_Concept_PriorityOrder.md) - Priority order in reservoir operations
- [33_ReservoirOperations.md](33_ReservoirOperations.md) - Overview of reservoir operations
- [34_OperationalConstraints.md](34_OperationalConstraints.md) - Operational constraints
- [35_OperatingRulesAndTimeseries.md](35_OperatingRulesAndTimeseries.md) - Operating rules and time series
- [36_SubTimestepCalculations.md](36_SubTimestepCalculations.md) - Sub-timestep calculation methodology
- [37_ReservoirSystemModels.md](37_ReservoirSystemModels.md) - Reservoir system models overview
- [38_ModelComparison.md](38_ModelComparison.md) - Model comparison methodology

### Guides and Tutorials (40-49)
- [40_Guide_Optimization.md](40_Guide_Optimization.md) - Optimization setup guide

### Performance Metrics (50-59)
- [50_Metric_RMSE.md](50_Metric_RMSE.md) - RMSE metric documentation
- [51_Metric_Reliability.md](51_Metric_Reliability.md) - Reliability metric documentation
- [52_PerformanceMetricParameters.md](52_PerformanceMetricParameters.md) - Performance metric parameters

## Documentation Conventions

1. **Numbering System**: Files are numbered according to their category:
   - 00-09: System Overview and Architecture
   - 10-19: Components
   - 20-29: Methods
   - 30-39: Concepts
   - 40-49: Guides and Tutorials
   - 50-59: Performance Metrics

2. **Component Documentation**: Files with `Component_` in their name document specific components in the system (e.g., `10_Component_Reservoir.md`).

3. **Method Documentation**: Files with `Method_` in their name document specific methods in the system (e.g., `20_Method_SetElevation.md`).

4. **Concept Documentation**: Files with `Concept_` in their name document general concepts and principles (e.g., `30_Concept_OperationPriorities.md`).

5. **Guide Documentation**: Files with `Guide_` in their name provide step-by-step instructions (e.g., `40_Guide_Optimization.md`).

6. **Metric Documentation**: Files with `Metric_` in their name document performance metrics (e.g., `50_Metric_RMSE.md`).

7. **Cross-References**: Documentation files reference each other where appropriate to guide readers to related information.

## Updating Documentation

When updating documentation:

1. Ensure all code changes are reflected in the relevant documentation files
2. Update the README.md if new documentation files are added
3. Maintain cross-references between related documentation files
4. Follow the established formatting and organization conventions

## Recent Updates

- March 31, 2025: Added comprehensive WaterPump documentation and implemented a logical numbering system for all documentation files
- March 25, 2025: Updated reservoir class and sub-timestep calculations documentation
- March 21, 2025: Added operation priorities and method documentation
