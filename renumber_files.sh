#!/bin/bash

# Change to the Documentation directory
cd /data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/Documentation/

# System Overview and Architecture (00-09)
# 01_SystemOverview.md stays the same
# 02_DataFlowDiagram.md stays the same
# 03_ComponentDiagram.md stays the same
# 04_SequenceDiagram.md stays the same
# 05_DependenciesAndStructure.md stays the same
mv Concept_SystemTopology.md 06_SystemTopology.md
mv Concept_TechnicalDiagrams.md 07_TechnicalDiagrams.md
# 08_TechnicalImplementation.md stays the same
mv Concept_TechnicalImplementation.md 09_TechnicalImplementationDetails.md

# Components (10-19)
mv Component_Reservoir.md 10_Component_Reservoir.md
mv Component_WaterPump.md 11_Component_WaterPump.md
mv Component_WaterPump_Design.md 12_Component_WaterPump_Design.md
mv Component_WaterPump_QuickRef.md 13_Component_WaterPump_QuickRef.md
mv Component_WaterPump_WaterBalance.md 14_Component_WaterPump_WaterBalance.md

# Methods (20-29)
mv Method_SetElevation.md 20_Method_SetElevation.md
mv Method_SetRelease.md 21_Method_SetRelease.md
mv Method_SetWithdraw.md 22_Method_SetWithdraw.md
mv Method_RbfRelease.md 23_Method_RbfRelease.md
mv Method_Adjust.md 24_Method_Adjust.md
mv Method_Balance.md 25_Method_Balance.md
mv 04_FactoryRegistry.md 26_FactoryRegistry.md

# Concepts (30-39)
mv Concept_OperationPriorities.md 30_Concept_OperationPriorities.md
mv Concept_MethodPriorities.md 31_Concept_MethodPriorities.md
mv Concept_PriorityOrder.md 32_Concept_PriorityOrder.md
mv 06_ReservoirOperations.md 33_ReservoirOperations.md
mv 07_OperationalConstraints.md 34_OperationalConstraints.md
mv Concept_OperatingRulesAndTimeseries.md 35_OperatingRulesAndTimeseries.md
mv Concept_SubTimestepCalculations.md 36_SubTimestepCalculations.md
mv Concept_ReservoirSystemModels.md 37_ReservoirSystemModels.md
mv Concept_ModelComparison.md 38_ModelComparison.md

# Guides and Tutorials (40-49)
mv Guide_Optimization.md 40_Guide_Optimization.md

# Performance Metrics (50-59)
mv 02_RMSE.md 50_Metric_RMSE.md
mv 03_Reliability.md 51_Metric_Reliability.md
mv 05_PerformanceMetricParameters.md 52_PerformanceMetricParameters.md

echo "File renumbering complete!"
