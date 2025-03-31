//------------------------------------------------------------------------------
// WaterPump - encapsulates information about a water pump topology type.
//------------------------------------------------------------------------------
// Copyright: See the COPYRIGHT file.
//------------------------------------------------------------------------------

#ifndef WaterPump_INCLUDED
#define WaterPump_INCLUDED

#include "Component.h"
#include "resj/Table.h"

class WaterPump : public Component
{
public:
    WaterPump(Component* owner = NULL);
    WaterPump(const WaterPump& pump, Component* owner = NULL);
    virtual ~WaterPump();

    WaterPump* copy(Component* owner);
    int construct(char** wp_list, int n_items);
    int freeDataSpace();
    int initialize();
    int print(FILE* fp);
    int setStates(char** states, int n_states);
    int solveMethod(TSDate& cur_date, int isPrimarySolution, double** group_val = NULL);

private:
    double _flow;          // Current flow rate
    double _pressure;      // Current pressure
    double _power;         // Power input
    double _prevFlow;      // Previous flow rate
    double _prevPressure;  // Previous pressure
    
    HourTS* _flow_ts;      // Flow timeseries
    HourTS* _pressure_ts;  // Pressure timeseries
    HourTS* _power_ts;     // Power timeseries
};

#endif