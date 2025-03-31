#include "WaterPump.h"

double WaterPump::getFlowRate() const {
    return flowRate;
}

double WaterPump::getHeadLoss() const {
    return headLoss;
}

double WaterPump::getPumpHead() const {
    return pumpHead;
}

int WaterPump::getPumpStatus() const {
    return _pumpStatus;
}

Component* WaterPump::getSource() const {
    return _source;
}

Component* WaterPump::getDestination() const {
    return _destination;
}

void WaterPump::setPowerInput(double power) {
    powerInput = power;
}

void WaterPump::setSource(Component* source) {
    _source = source;

    // Set the source type based on the component type
    if (source) {
        if (strcmp(source->_type, "RESERVOIR") == 0) {
            _sourceType = 1; // Reservoir
        } else {
            _sourceType = 0; // Node
        }

        // Store the source ID
        strcpy(_sourceID, source->getID());
    }
}

void WaterPump::setDestination(Component* destination) {
    _destination = destination;

    // Set the destination type based on the component type
    if (destination) {
        if (strcmp(destination->_type, "RESERVOIR") == 0) {
            _destinationType = 1; // Reservoir
        } else {
            _destinationType = 0; // Node
        }

        // Store the destination ID
        strcpy(_destinationID, destination->getID());
    }
}
