#include "WaterPump.h"
#include "resj_main.h"

WaterPump::WaterPump() : Component() {
    initialize();
}

WaterPump::WaterPump(const WaterPump& pump) : Component(pump) {
    initialize();

    // Copy physical properties
    pumpEfficiency = pump.pumpEfficiency;
    pipeLength = pump.pipeLength;
    pipeDiameter = pump.pipeDiameter;
    pipeRoughness = pump.pipeRoughness;
    waterDensity = pump.waterDensity;
    gravity = pump.gravity;
    heightDifference = pump.heightDifference;
    powerInput = pump.powerInput;
    flowRate = pump.flowRate;
    headLoss = pump.headLoss;
    pumpHead = pump.pumpHead;

    // Copy source and destination
    _source = pump._source;
    _destination = pump._destination;
    _sourceType = pump._sourceType;
    _destinationType = pump._destinationType;
    strcpy(_sourceID, pump._sourceID);
    strcpy(_destinationID, pump._destinationID);

    // Copy operation parameters
    _operationMode = pump._operationMode;
    _startDate = pump._startDate;
    _endDate = pump._endDate;
    _pumpStatus = pump._pumpStatus;

    // Copy rule-based parameters
    _minSourceLevel = pump._minSourceLevel;
    _maxDestLevel = pump._maxDestLevel;
    _minPowerAvailable = pump._minPowerAvailable;

    // Copy time series
    if(pump._flow_ts) {
        _flow_ts = new HourTS(*(pump._flow_ts));
    }
    if(pump._power_ts) {
        _power_ts = new HourTS(*(pump._power_ts));
    }
    if(pump._status_ts) {
        _status_ts = new HourTS(*(pump._status_ts));
    }
}

WaterPump::~WaterPump() {
    freeDataSpace();
}

WaterPump* WaterPump::copy() {
    return new WaterPump(*this);
}