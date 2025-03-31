#!/bin/bash

# Change to the Documentation directory
cd /data/rgeressu/rgeressu/utawrappedNwsrfsModels-FIRO/resj/Documentation/

# Component Documentation
mv reservoir_class.md Component_Reservoir.md
mv waterpump.md Component_WaterPump.md

# Method Documentation
mv SetElevation.md Method_SetElevation.md
mv SetRelease.md Method_SetRelease.md
mv SetWithdraw.md Method_SetWithdraw.md
mv adjust_class.md Method_Adjust.md
mv balance.md Method_Balance.md
mv rbf_release_classes.md Method_RbfRelease.md

# Concept Documentation
mv method_priorities.md Concept_MethodPriorities.md
mv operation_priorities.md Concept_OperationPriorities.md
mv priorityOrder.md Concept_PriorityOrder.md
mv system_topology.md Concept_SystemTopology.md
mv technical_implementation.md Concept_TechnicalImplementation.md
mv technical_diagrams.md Concept_TechnicalDiagrams.md
mv sub_timestep_calculations.md Concept_SubTimestepCalculations.md
mv operating_rules_and_timeseries.md Concept_OperatingRulesAndTimeseries.md
mv model_comparison.md Concept_ModelComparison.md
mv reservoir_system_models.md Concept_ReservoirSystemModels.md

# Guide Documentation
mv optimization_setup_guide.md Guide_Optimization.md

# WaterPump Documentation
mv WaterPump_Component_Design.md Component_WaterPump_Design.md
mv WaterPump_README.md Component_WaterPump_QuickRef.md
mv WaterPump_WaterBalance.md Component_WaterPump_WaterBalance.md

echo "File renaming complete!"
