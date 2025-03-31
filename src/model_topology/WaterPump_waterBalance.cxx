#include "WaterPump.h"
#include "resj_main.h"
#include "Node.h"
#include "Reservoir.h"
#include "HourTS.h"

/**
 * Sets up the special tie connections for water balance between the pump,
 * its source, and its destination.
 *
 * This method creates time series for tracking water withdrawn from the source
 * and delivered to the destination, and connects them to the appropriate components.
 *
 * @return STATUS_SUCCESS if successful, STATUS_FAILURE otherwise
 */
int WaterPump::setupWaterBalanceConnections() {
    char routine[] = "WaterPump::setupWaterBalanceConnections";

    // Check if source and destination are set
    if (!_source || !_destination) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - Source or destination not set for WaterPump %s.",
            errorStr, routine, _id);
        return STATUS_FAILURE;
    }

    // Initialize time series for source withdrawal
    _source_withdraw_ts.setDate1(Method::getForecastDate1());
    _source_withdraw_ts.setDate2(Method::getForecastDate2());
    _source_withdraw_ts.setDataInterval(Method::getTimeInterval(), Method::getTimeMult());
    if (_source_withdraw_ts.allocateDataSpace()) {
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
            "%s (%s) - Troubles allocating data space for source withdrawal time series on %s.",
            warnStr, routine, _id);
        return STATUS_FAILURE;
    }

    // Initialize time series for destination inflow
    _dest_inflow_ts.setDate1(Method::getForecastDate1());
    _dest_inflow_ts.setDate2(Method::getForecastDate2());
    _dest_inflow_ts.setDataInterval(Method::getTimeInterval(), Method::getTimeMult());
    if (_dest_inflow_ts.allocateDataSpace()) {
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
            "%s (%s) - Troubles allocating data space for destination inflow time series on %s.",
            warnStr, routine, _id);
        return STATUS_FAILURE;
    }

    // Set up identifiers for the time series
    char sourceIdStr[MAXC];
    sprintf(sourceIdStr, ">>SpecialTie<<WaterPump-%s_WithdrawFrom%s", _id, _source->getID());
    _source_withdraw_ts.setDescription(sourceIdStr);

    char destIdStr[MAXC];
    sprintf(destIdStr, ">>SpecialTie<<WaterPump-%s_DeliverTo%s", _id, _destination->getID());
    _dest_inflow_ts.setDescription(destIdStr);

    // Connect the time series to the source and destination components
    // For the source, we need to handle it differently based on the component type
    if (_sourceType == 1) { // Reservoir
        // For reservoirs, we need to add to the withdrawal
        Reservoir* res = static_cast<Reservoir*>(_source);
        // We don't directly connect to the withdrawal, but we'll update it in updateWaterBalance
    } else { // Node
        // For nodes, we need to add to the diversion
        Node* node = static_cast<Node*>(_source);
        // We don't directly connect to the diversion, but we'll update it in updateWaterBalance
    }

    // For the destination, we connect to the inflow
    if (_destination->setInflowTS(&_dest_inflow_ts)) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - Troubles setting inflow time series to destination %s for WaterPump %s.",
            errorStr, routine, _destination->getID(), _id);
        return STATUS_FAILURE;
    }

    // Set special tie flags
    _specialTieOut = 1;
    _destination->_specialTieIn = 1;

    return STATUS_SUCCESS;
}

/**
 * Updates the water balance in the source and destination components.
 *
 * This method updates the time series for water withdrawn from the source
 * and delivered to the destination based on the current flow rate.
 *
 * @param date The current date
 */
void WaterPump::updateWaterBalance(TSDate& date) {
    // Set the flow values in the time series
    _source_withdraw_ts.setDataValue(date, flowRate);
    _dest_inflow_ts.setDataValue(date, flowRate);

    // Update the source component based on its type
    if (_sourceType == 1) { // Reservoir
        Reservoir* res = static_cast<Reservoir*>(_source);
        // Add to the withdrawal
        if (res->_withdraw == MISSING) {
            res->_withdraw = flowRate;
        } else {
            res->_withdraw += flowRate;
        }
    } else { // Node
        Node* node = static_cast<Node*>(_source);
        // Add to the diversion
        node->_diversion += flowRate;
    }

    // The destination inflow is handled automatically through the time series connection
}
