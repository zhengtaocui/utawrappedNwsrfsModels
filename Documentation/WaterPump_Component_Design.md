# WaterPump Component Design

## Current Architecture

Currently, the `WaterPump` class is implemented as a `ReservoirMethod`, which means:

1. It's owned by a `Reservoir` component
2. It affects the reservoir's behavior through the `_owner->_loss` parameter
3. It's not a standalone component in the model topology

## Proposed Architecture

The proposed architecture would make `WaterPump` a standalone `Component` (like `Reservoir`, `Node`, and `Reach`), which would:

1. Allow pumps to exist independently in the model topology
2. Enable pumps to have their own methods (similar to how reservoirs have methods)
3. Provide a more intuitive representation of the physical system

## Implementation Plan

### 1. Create New WaterPump Component Class

```cpp
// WaterPumpComponent.h
#ifndef WaterPumpComponent_INCLUDED
#define WaterPumpComponent_INCLUDED

#include "Component.h"
#include "HourTS.h"

class WaterPumpComponent : public Component
{
public:
    WaterPumpComponent();
    WaterPumpComponent(const WaterPumpComponent&);
    virtual ~WaterPumpComponent();

    // Required Component methods
    int initialize();
    int setStates(char**, int);
    
    // WaterPump-specific methods
    int setPumpParameters(double efficiency, double pipeLength, double pipeDiameter, 
                         double pipeRoughness, double heightDifference, double powerInput);
    int setSource(Component* source);
    int setDestination(Component* destination);
    
    // Accessor methods
    double getFlowRate() const;
    double getPowerConsumption() const;
    int getPumpStatus() const;
    Component* getSource() const;
    Component* getDestination() const;

private:
    // Physical properties
    double _pumpEfficiency;
    double _pipeLength;
    double _pipeDiameter;
    double _pipeRoughness;
    double _waterDensity;
    double _gravity;
    double _flowRate;
    double _headLoss;
    double _pumpHead;
    double _heightDifference;
    double _powerInput;
    double _powerConsumption;

    // Source and destination
    Component* _source;
    Component* _destination;
    int _sourceType;          // 0 = Node, 1 = Reservoir
    int _destinationType;     // 0 = Node, 1 = Reservoir
    char _sourceID[MAXC];
    char _destinationID[MAXC];

    // Operation parameters
    int _operationMode;       // 0 = continuous, 1 = scheduled, 2 = rule-based
    TSDate _startDate;
    TSDate _endDate;
    int _pumpStatus;          // 0 = off, 1 = on

    // Rule-based operation
    double _minSourceLevel;
    double _maxDestLevel;
    double _minPowerAvailable;

    // Time series
    HourTS* _flow_ts;
    HourTS* _power_ts;
    HourTS* _status_ts;

    // Helper methods
    double calculateReynoldsNumber(double flowVelocity, double waterViscosity) const;
    double calculateFrictionFactor(double reynoldsNumber) const;
    double calculateHeadLoss(double flowVelocity);
    double calculatePumpHead(double reservoirHeightDifference, double flowVelocity);
    double calculateFlowRate(double reservoirHeightDifference, double powerInput);
    bool isOperational(TSDate& currentDate) const;
    bool shouldPumpBeOn(TSDate& currentDate) const;
};

#endif
```

### 2. Create WaterPump Method Classes

Similar to how reservoirs have methods like `SetRelease`, `SetElevation`, etc., the WaterPump component could have methods:

```cpp
// WaterPumpMethod.h (base class)
#ifndef WaterPumpMethod_INCLUDED
#define WaterPumpMethod_INCLUDED

#include "Method.h"
#include "WaterPumpComponent.h"

class WaterPumpMethod : public Method
{
public:
    WaterPumpMethod(WaterPumpComponent* owner = NULL);
    WaterPumpMethod(const WaterPumpMethod&, WaterPumpComponent* owner = NULL);
    virtual ~WaterPumpMethod();

    // Common functionality for all WaterPump methods
protected:
    WaterPumpComponent* _owner;
};

// Example specific methods:
// SetPumpPower.h - Method to set pump power
// SetPumpSchedule.h - Method to set pump schedule
// SetPumpRules.h - Method to set pump operation rules
```

### 3. Update Model Topology Parsing

The model topology parsing code would need to be updated to recognize `WATERPUMP` as a component type:

```cpp
// In ResJSys_parseTopology.cxx
else if (!strcasecmp(list[0], "WATERPUMP")) {
    comp = new WaterPumpComponent();
}
```

### 4. Update Simulation Logic

The simulation logic would need to be updated to handle WaterPump components:

1. Ensure WaterPump components are solved in the correct order in the network
2. Handle connections between WaterPump components and other components
3. Update water balance calculations to account for water moved by pumps

### 5. Migration Strategy

To migrate from the current ReservoirMethod implementation to the new Component implementation:

1. Create a compatibility layer that allows existing models to continue working
2. Provide a conversion tool to update model configuration files
3. Update documentation to reflect the new architecture
4. Gradually phase out the old implementation

## Benefits of the New Architecture

1. **More Intuitive Modeling**: Pumps are physical components in the real world, so modeling them as components is more intuitive.
2. **Greater Flexibility**: Pumps can be connected to any components, not just reservoirs.
3. **Enhanced Functionality**: Pumps can have their own methods, allowing for more sophisticated pump operations.
4. **Better Encapsulation**: Pump-specific functionality is encapsulated in the WaterPump component.
5. **Improved Extensibility**: New pump types or methods can be added more easily.

## Challenges and Considerations

1. **Backward Compatibility**: Existing models using the ReservoirMethod implementation would need to be updated.
2. **Testing**: Extensive testing would be required to ensure the new implementation behaves correctly.
3. **Documentation**: Documentation would need to be updated to reflect the new architecture.
4. **Performance**: The impact on simulation performance would need to be evaluated.

## Conclusion

Converting the WaterPump class from a ReservoirMethod to a Component would provide a more intuitive and flexible representation of pumps in the model. However, it would require significant changes to the codebase and careful consideration of backward compatibility. A phased approach with thorough testing is recommended.
