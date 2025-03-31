# Method Execution Priority Structure

This document outlines how method execution priorities are handled in the RESJ codebase.

## Priority Determination Factors

1. **Component Solving Order**: 
- Components are solved recursively starting with "sons" (upstream components) first
- Each component gets assigned a solution number through `Component::setSolutionOrder`
- Ensures upstream components are calculated before downstream ones

2. **Method Execution Order within Components**:
- Methods execute in order of appearance in the RULES section of model definition
- Reordering happens from parameters section order to match RULES section order
- Controlled via `Component::addExpression` and `Component::addMethod`

3. **Combo Methods (SetMin, SetMax, SetSum)**:
Each has specific priority handling:
- `SetMin`: Takes minimum value among group methods
- `SetMax`: Takes maximum value among group methods  
- `SetSum`: Sums values from group methods

4. **Active/Inactive State Handling**:
- Methods can be marked inactive (`_Active = -1`) if dominated by other methods
- In `SetMax`: Methods with lower values marked inactive
- In `SetMin`: Methods with higher values marked inactive
- Only dominant method remains active

5. **Expression-Based Activation**:
- Each method has associated expression determining execution
- False expression evaluation skips method entirely
- Provides conditional execution based on model state

## Priority System Ensures

1. Upstream calculations complete first
2. Methods execute in RULES section order
3. Combo methods enforce priority rules over group members
4. Only one method in combo method group remains active
5. Expression conditions can override execution regardless of other priority rules

## Related Documentation
For specific details about how priorities are handled between reservoir operation methods (SetRelease, SetElevation, SetWithdrawal), see operation_priorities.md.

This priority system allows the model to handle conflicts through well-defined execution order and explicit dominance rules via combo methods.