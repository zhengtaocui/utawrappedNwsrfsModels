#include "WaterPump.h"
#include "resj_main.h"
#include "Node.h"
#include "Reservoir.h"

int WaterPump::initialize() {
    strcpy(_type, "WATERPUMP");

    // Initialize physical properties
    pumpEfficiency = 0.8;
    pipeLength = 100.0;
    pipeDiameter = 0.1;
    pipeRoughness = 0.00015;
    waterDensity = 997.0;
    gravity = 9.81;
    flowRate = 0.0;
    headLoss = 0.0;
    pumpHead = 0.0;
    heightDifference = 0.0;
    powerInput = 0.0;

    // Initialize source and destination
    _source = NULL;
    _destination = NULL;
    _sourceType = 0;
    _destinationType = 0;
    strcpy(_sourceID, "");
    strcpy(_destinationID, "");

    // Initialize operation parameters
    _operationMode = PUMP_MODE_CONTINUOUS;
    _pumpStatus = PUMP_STATUS_OFF;
    _minSourceLevel = 0.0;
    _maxDestLevel = 0.0;
    _minPowerAvailable = 0.0;

    // Initialize time series
    _flow_ts = NULL;
    _power_ts = NULL;
    _status_ts = NULL;

    return STATUS_SUCCESS;
}

int WaterPump::finalizeSolution(TSDate& cur_date) {
    // Update time series if they exist
    if (_flow_ts) {
        _flow_ts->setDataValue(cur_date, flowRate);
    }
    if (_power_ts) {
        double actualPower = (waterDensity * gravity * flowRate * pumpHead) / pumpEfficiency;
        _power_ts->setDataValue(cur_date, actualPower);
    }
    if (_status_ts) {
        _status_ts->setDataValue(cur_date, _pumpStatus);
    }

    // Update water balance time series
    _source_withdraw_ts.setDataValue(cur_date, flowRate);
    _dest_inflow_ts.setDataValue(cur_date, flowRate);

    return STATUS_SUCCESS;
}

int WaterPump::freeDataSpace() {
    if (_flow_ts) {
        delete _flow_ts;
        _flow_ts = NULL;
    }
    if (_power_ts) {
        delete _power_ts;
        _power_ts = NULL;
    }
    if (_status_ts) {
        delete _status_ts;
        _status_ts = NULL;
    }
    return STATUS_SUCCESS;
}

void WaterPump::printContents(FILE* fp) {
    fprintf(fp, "WaterPump \"%s\":\n", _id);
    fprintf(fp, "  Physical Properties:\n");
    fprintf(fp, "    Efficiency: %f\n", pumpEfficiency);
    fprintf(fp, "    Pipe Length: %f m\n", pipeLength);
    fprintf(fp, "    Pipe Diameter: %f m\n", pipeDiameter);
    fprintf(fp, "    Height Difference: %f m\n", heightDifference);
    fprintf(fp, "    Power Input: %f W\n", powerInput);
    fprintf(fp, "    Current Flow Rate: %f m³/s\n", flowRate);

    fprintf(fp, "  Connectivity:\n");
    fprintf(fp, "    Source: %s (%s)\n", _sourceID, _sourceType == 0 ? "NODE" : "RESERVOIR");
    fprintf(fp, "    Destination: %s (%s)\n", _destinationID, _destinationType == 0 ? "NODE" : "RESERVOIR");

    fprintf(fp, "  Operation:\n");
    fprintf(fp, "    Mode: %s\n",
        _operationMode == PUMP_MODE_CONTINUOUS ? "CONTINUOUS" :
        _operationMode == PUMP_MODE_SCHEDULED ? "SCHEDULED" : "RULE_BASED");
    fprintf(fp, "    Status: %s\n", _pumpStatus == PUMP_STATUS_ON ? "ON" : "OFF");
}

double* WaterPump::getInternalValuePtr(char* key) {
    if(!strcasecmp(key, "FLOW")) {
        return &flowRate;
    }
    else if(!strcasecmp(key, "HEAD")) {
        return &pumpHead;
    }
    else if(!strcasecmp(key, "POWER")) {
        return &powerInput;
    }
    return NULL;
}

int WaterPump::setStates(char** states, int n_items) {
    char routine[] = "WaterPump::setStates";
    char **list = NULL;
    int nlist = 0;

    for(int i = 0; i < n_items; i++) {
        if(strlen(states[i]) == 0 || states[i][0] == '#') {
            continue;
        }

        list = BreakStringList(states[i], " \n\t", DELIM_SKIP_BLANKS, &nlist);
        if(list == NULL || nlist == 0) {
            logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                "%s (%s) - Troubles getting states for WaterPump %s.",
                errorStr, routine, _id);
        }

        if(!strcasecmp(list[0], "FLOW")) {
            if(nlist > 1) {
                flowRate = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "STATUS")) {
            if(nlist > 1) {
                _pumpStatus = atoi(list[1]);
            }
        }

        if(list) {
            list = FreeStringList(list);
        }
    }

    return STATUS_SUCCESS;
}