#include "PumpOperation.h"
#include "ResJ.h"  // For STATUS_SUCCESS/FAILURE and other constants
#include "Reservoir.h"  // For Reservoir class
#include "Node.h"  // For Node class
#include <string.h>

// Define logging levels if not already defined
#ifndef DEBUG_LEVEL
#define DEBUG_LEVEL 1
#endif

#ifndef FATAL_LEVEL
#define FATAL_LEVEL 2
#endif

// Define logging function if not already defined
#ifndef logMessageWithArgsAndExitOnError
#define logMessageWithArgsAndExitOnError(level, format, ...) fprintf(stderr, format, __VA_ARGS__)
#endif

// Define error and warning strings if not already defined
#ifndef errorStr
static char errorStr[] = "0          **ERROR**";
#endif

#ifndef warnStr
static char warnStr[] = "0**WARNING**";
#endif

PumpOperation::PumpOperation(WaterPump* owner) : Method() {
    initialize();
    _group_id = PUMP_METHOD;
    _owner = owner;
    strcpy(_type, "PUMPOPERATION");
}

PumpOperation::PumpOperation(const PumpOperation& method, WaterPump* owner) : Method(method) {
    initialize();
    _group_id = method._group_id;
    _owner = owner;
    _elev_flow_tbl = method._elev_flow_tbl;
    _minFlow = method._minFlow;
    _maxFlow = method._maxFlow;
    _interpolateAll = method._interpolateAll;
}

PumpOperation::~PumpOperation() {
}

int PumpOperation::initialize() {
    _minFlow = 0.0;
    _maxFlow = 0.0;
    _interpolateAll = true;
    return STATUS_SUCCESS;
}

int PumpOperation::construct(char** param_list, int n_items) {
    char routine[] = "PumpOperation::construct";
    char **list = NULL;
    int nlist = 0;

    for(int i = 0; i < n_items; i++) {
        if(strlen(param_list[i]) == 0 || param_list[i][0] == '#') {
            continue;
        }

        list = BreakStringList(param_list[i], " \n\t", DELIM_SKIP_BLANKS, &nlist);
        if(!list || nlist == 0) {
            continue;
        }

        if(!strcasecmp(list[0], "VALUES")) {
            // Allocate space for the elevation-flow table
            int numRows = 0;
            for(int j = i+1; j < n_items; j++) {
                if(strstr(param_list[j], "ENDVALUES")) break;
                numRows++;
            }

            if(_elev_flow_tbl.allocateDataSpace(numRows)) {
                logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                    "%s %s Failed to allocate table space", errorStr, routine);
                return STATUS_FAILURE;
            }

            // Read elevation-flow values
            int row = 0;
            while(++i < n_items) {
                list = BreakStringList(param_list[i], " \n\t", DELIM_SKIP_BLANKS, &nlist);
                if(!list || nlist == 0) continue;
                if(!strcasecmp(list[0], "ENDVALUES")) break;

                if(nlist < 2) {
                    logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                        "%s %s Not enough values on line %s", errorStr, routine, list[0]);
                    return STATUS_FAILURE;
                }

                double elev = atof(list[0]);
                double flow = atof(list[1]);
                _elev_flow_tbl.populate(row, 0, elev);
                _elev_flow_tbl.populate(row, 1, flow);
                row++;
            }
        }
        else if(!strcasecmp(list[0], "INTERPOLATE")) {
            if(nlist > 1 && !strcasecmp(list[1], "ALL")) {
                _interpolateAll = true;
            } else {
                _interpolateAll = false;
            }
        }

        if(list) {
            list = FreeStringList(list);
        }
    }

    _is_constructed = 1;
    return STATUS_SUCCESS;
}

int PumpOperation::solve(TSDate& cur_date) {
    char routine[] = "PumpOperation::solve";
    if(!_owner) return STATUS_FAILURE;

    WaterPump* pump = static_cast<WaterPump*>(_owner);

    // Get source elevation
    double sourceElev = 0.0;
    if(pump->getSource()) {
        // Get elevation from source component
        Component* source = pump->getSource();
        // Check if source is a Reservoir by checking the type string
        if (strcmp(source->_type, "RESERVOIR") == 0) {
            Reservoir* res = static_cast<Reservoir*>(source);
            sourceElev = res->_pool;  // Use pool elevation
        } else if (strcmp(source->_type, "NODE") == 0) {
            // For nodes, we might use a different property
            // Since Node doesn't have an _elevation member, use a default value
            // In a real implementation, we would need to determine what property to use
            sourceElev = 0.0;  // Default value
        }
    }

    // Look up target flow rate for current elevation using Table lookup method
    double targetFlow = 0.0;
    if(_interpolateAll) {
        targetFlow = _elev_flow_tbl.lookup(sourceElev, 1, ALLOW_BOUNDS);
    } else {
        // Find exact match only
        for(int i = 0; i < _elev_flow_tbl.getNRows(); i++) {
            if(_elev_flow_tbl.lookup(i, 0) == sourceElev) {
                targetFlow = _elev_flow_tbl.lookup(i, 1);
                break;
            }
        }
    }

    if(targetFlow > 0.0) {
        // Set pump status to ON
        pump->setPumpStatus(PUMP_STATUS_ON);
        // Since setPowerInput is private, we can't call it directly
        // In a real implementation, we would need a public method to set the flow rate
        // For now, we'll just set the status
    } else {
        pump->setPumpStatus(PUMP_STATUS_OFF);
        if(_interpolateAll) {
            logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                "%s %s No valid flow found for elevation %f",
                warnStr, routine, sourceElev);
        }
    }

    return STATUS_SUCCESS;
}

int PumpOperation::setOperationTable(Table& table) {
    _elev_flow_tbl = table;
    return STATUS_SUCCESS;
}

Component* PumpOperation::getOwner() {
    return _owner;
}

int PumpOperation::print(FILE* fp) {
    char routine[] = "PumpOperation::print";

    if(!fp) {
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
            "%s %s Cannot print PumpOperation info - null FILE*",
            errorStr, routine);
        return STATUS_FAILURE;
    }

    fprintf(fp, "PumpOperation method \"%s\" owned by WaterPump \"%s\".\n",
        _id, _owner->getID());

    fprintf(fp, "Operation Parameters:\n");
    fprintf(fp, "  Interpolate All: %s\n", _interpolateAll ? "Yes" : "No");
    fprintf(fp, "  Min Flow: %f\n", _minFlow);
    fprintf(fp, "  Max Flow: %f\n", _maxFlow);

    fprintf(fp, "Operation Table:\n");
    // Manually print table since Table class doesn't have a print method
    fprintf(fp, "  Elevation   Flow\n");
    fprintf(fp, "  ---------   ----\n");
    for(int i = 0; i < _elev_flow_tbl.getNRows(); i++) {
        fprintf(fp, "  %9.2f   %9.2f\n",
                _elev_flow_tbl.lookup(i, 0),
                _elev_flow_tbl.lookup(i, 1));
    }

    return STATUS_SUCCESS;
}