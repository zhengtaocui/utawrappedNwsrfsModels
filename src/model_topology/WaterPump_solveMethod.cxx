#include "WaterPump.h"
#include "resj_main.h"
#include "Node.h"
#include "Reservoir.h"
#include <math.h>  // For M_PI and pow

int WaterPump::solveMethod(TSDate& cur_date, int isPrimarySolution, double** group_val) {
    char routine[] = "WaterPump::solveMethod";

    // Check if pump should be operational based on date and rules
    if (!isOperational(cur_date)) {
        _pumpStatus = PUMP_STATUS_OFF;
        flowRate = 0.0;
        headLoss = 0.0;
        pumpHead = 0.0;

        // Record status, flow, and power in time series if available
        if (_status_ts) {
            _status_ts->setDataValue(cur_date, PUMP_STATUS_OFF);
        }
        if (_flow_ts) {
            _flow_ts->setDataValue(cur_date, 0.0);
        }
        if (_power_ts) {
            _power_ts->setDataValue(cur_date, 0.0);
        }

        // Only set the component values if calling function is not a ComboMethod
        if (!group_val) {
            // Update component values
            // In a real implementation, we would need to update the source and destination
            // components based on the flow
            // Since Component doesn't have a _loss member, we can't set it directly
        } else {
            *group_val[0] = 0.0;
        }

        return STATUS_SUCCESS;
    }

    // If we get here, the pump should be on
    _pumpStatus = PUMP_STATUS_ON;

    // Calculate height difference between source and destination if not already set
    if (heightDifference == 0.0 && _source && _destination) {
        double sourceElev = 0.0;
        double destElev = 0.0;

        // Get source elevation
        if (_sourceType == 1) { // Reservoir
            Reservoir* res = static_cast<Reservoir*>(_source);
            sourceElev = res->_pool;
        }

        // Get destination elevation
        if (_destinationType == 1) { // Reservoir
            Reservoir* res = static_cast<Reservoir*>(_destination);
            destElev = res->_pool;
        }

        // Calculate height difference (positive means pumping uphill)
        heightDifference = destElev - sourceElev;
    }

    // Calculate flow rate based on current parameters
    flowRate = calculateFlowRate(heightDifference, powerInput);

    // Calculate actual power consumption based on flow rate and head
    double flowArea = M_PI * pow(pipeDiameter/2, 2);
    double flowVelocity = flowRate / flowArea;
    double head = calculatePumpHead(heightDifference, flowVelocity);
    double actualPowerConsumption = (waterDensity * gravity * flowRate * head) / pumpEfficiency;

    // Record flow, power consumption, and status in time series if available
    if (_flow_ts) {
        _flow_ts->setDataValue(cur_date, flowRate);
    }
    if (_power_ts) {
        _power_ts->setDataValue(cur_date, actualPowerConsumption);
    }
    if (_status_ts) {
        _status_ts->setDataValue(cur_date, PUMP_STATUS_ON);
    }

    // Update water balance in source and destination components
    updateWaterBalance(cur_date);

    // Only set the component values if calling function is not a ComboMethod
    if (!group_val) {
        // Update component values
        // In a real implementation, we would need to update the source and destination
        // components based on the flow
        // Since Component doesn't have a _loss member, we can't set it directly
    } else {
        *group_val[0] = flowRate;
    }

    return STATUS_SUCCESS;
}
