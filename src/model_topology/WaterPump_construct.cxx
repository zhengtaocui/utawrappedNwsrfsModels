#include "WaterPump.h"
#include "resj_main.h"

int WaterPump::construct(char** wp_list, int n_items) {
    char routine[] = "WaterPump::construct";
    char **list = NULL;
    int nlist = 0;

    for(int i = 0; i < n_items; i++) {
        if(strlen(wp_list[i]) == 0 || wp_list[i][0] == '#') {
            continue;
        }

        list = BreakStringList(wp_list[i], " \n\t", DELIM_SKIP_BLANKS, &nlist);
        if(list == NULL || nlist == 0) {
            logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                "%s (%s) - Troubles getting data for WaterPump %s.",
                errorStr, routine, _id);
        }

        if(!strcasecmp(list[0], "EFFICIENCY")) {
            if(nlist > 1) {
                pumpEfficiency = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "PIPE_LENGTH")) {
            if(nlist > 1) {
                pipeLength = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "PIPE_DIAMETER")) {
            if(nlist > 1) {
                pipeDiameter = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "PIPE_ROUGHNESS")) {
            if(nlist > 1) {
                pipeRoughness = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "HEIGHT_DIFFERENCE")) {
            if(nlist > 1) {
                heightDifference = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "POWER_INPUT")) {
            if(nlist > 1) {
                powerInput = atof(list[1]);
            }
        }
        else if(!strcasecmp(list[0], "SOURCE")) {
            if(nlist > 2) {
                strcpy(_sourceID, list[1]);
                if(!strcasecmp(list[2], "NODE")) {
                    _sourceType = 0;
                } else if(!strcasecmp(list[2], "RESERVOIR")) {
                    _sourceType = 1;
                } else {
                    logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                        "%s %s - Invalid source type %s for WaterPump %s. Must be NODE or RESERVOIR.",
                        errorStr, routine, list[2], _id);
                }
            }
        }
        else if(!strcasecmp(list[0], "DESTINATION")) {
            if(nlist > 2) {
                strcpy(_destinationID, list[1]);
                if(!strcasecmp(list[2], "NODE")) {
                    _destinationType = 0;
                } else if(!strcasecmp(list[2], "RESERVOIR")) {
                    _destinationType = 1;
                } else {
                    logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                        "%s %s - Invalid destination type %s for WaterPump %s. Must be NODE or RESERVOIR.",
                        errorStr, routine, list[2], _id);
                }
            }
        }
        else if(!strcasecmp(list[0], "OPERATION_MODE")) {
            if(nlist > 1) {
                if(!strcasecmp(list[1], "CONTINUOUS")) {
                    _operationMode = PUMP_MODE_CONTINUOUS;
                } else if(!strcasecmp(list[1], "SCHEDULED")) {
                    _operationMode = PUMP_MODE_SCHEDULED;
                } else if(!strcasecmp(list[1], "RULE_BASED")) {
                    _operationMode = PUMP_MODE_RULE_BASED;
                } else {
                    logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                        "%s %s - Invalid operation mode %s for WaterPump %s. Must be CONTINUOUS, SCHEDULED, or RULE_BASED.",
                        errorStr, routine, list[1], _id);
                }
            }
        }

        if(list) {
            list = FreeStringList(list);
        }
    }

    // Validate parameters
    if(pumpEfficiency <= 0.0 || pumpEfficiency > 1.0) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - Invalid pump efficiency (%f) for WaterPump %s.",
            errorStr, routine, pumpEfficiency, _id);
    }

    if(pipeLength <= 0.0) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - Invalid pipe length (%f) for WaterPump %s.",
            errorStr, routine, pipeLength, _id);
    }

    if(pipeDiameter <= 0.0) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - Invalid pipe diameter (%f) for WaterPump %s.",
            errorStr, routine, pipeDiameter, _id);
    }

    if(_sourceID[0] == '\0') {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - No source specified for WaterPump %s.",
            errorStr, routine, _id);
    }

    if(_destinationID[0] == '\0') {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s (%s) - No destination specified for WaterPump %s.",
            errorStr, routine, _id);
    }

    strcpy(_type, "WATERPUMP");
    // No need to set _is_constructed as it's not a member of Component

    // Note: We can't set up water balance connections here because the source and destination
    // components might not be fully initialized yet. This will be done in the ResJSys::parseTopology
    // method after all components are created and linked.

    return STATUS_SUCCESS;
}