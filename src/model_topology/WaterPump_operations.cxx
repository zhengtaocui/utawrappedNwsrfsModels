#include "WaterPump.h"
#include "resj_main.h"
#include "Node.h"
#include "Reservoir.h"

bool WaterPump::isOperational(TSDate& currentDate) const {
    if (_operationMode == PUMP_MODE_CONTINUOUS) {
        return true;
    }
    else if (_operationMode == PUMP_MODE_SCHEDULED) {
        return (currentDate >= _startDate && currentDate <= _endDate);
    }
    return shouldPumpBeOn(currentDate);
}

bool WaterPump::shouldPumpBeOn(TSDate& currentDate) const {
    // For continuous mode, always on
    if (_operationMode == PUMP_MODE_CONTINUOUS) {
        return true;
    }

    // For scheduled mode, check date range
    if (_operationMode == PUMP_MODE_SCHEDULED) {
        return (currentDate >= _startDate && currentDate <= _endDate);
    }

    // For rule-based mode, check all conditions
    if (_operationMode == PUMP_MODE_RULE_BASED) {
        // Check power availability
        if (powerInput < _minPowerAvailable) {
            return false;
        }

        // Check source level
        double sourceLevel = 0.0;
        if (_sourceType == 1) { // Reservoir
            Reservoir* res = static_cast<Reservoir*>(_source);
            sourceLevel = res->_pool;
        }
        if (sourceLevel < _minSourceLevel) {
            return false;
        }

        // Check destination level
        double destLevel = 0.0;
        if (_destinationType == 1) { // Reservoir
            Reservoir* res = static_cast<Reservoir*>(_destination);
            destLevel = res->_pool;
        }
        if (destLevel > _maxDestLevel) {
            return false;
        }

        // All conditions satisfied
        return true;
    }

    return false;
}

void WaterPump::setPumpStatus(int status) {
    if (status != PUMP_STATUS_ON && status != PUMP_STATUS_OFF) {
        return;
    }
    _pumpStatus = status;

    // Update flow rate based on status
    if (_pumpStatus == PUMP_STATUS_OFF) {
        flowRate = 0.0;
        headLoss = 0.0;
        pumpHead = 0.0;
    }
}