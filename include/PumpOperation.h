#ifndef PumpOperation_INCLUDED
#define PumpOperation_INCLUDED

#include "Method.h"
#include "WaterPump.h"
#include "resj/Table.h"
#include "resj/TSDate.h"  // Fixed include path

class PumpOperation : public Method {
public:
    PumpOperation(WaterPump* owner = NULL);
    PumpOperation(const PumpOperation& method, WaterPump* owner = NULL);
    virtual ~PumpOperation();

    // Required Method virtual functions 
    virtual PumpOperation* copy(Component* owner);
    virtual int construct(char** param_list, int n_items);
    virtual int freeDataSpace() { return STATUS_SUCCESS; }
    virtual int print(FILE* fp);
    virtual int solveMethod(TSDate& date, int isPrimarySolution, double** table = NULL) {
        return solve(date);  // Delegate to our internal solve implementation
    }
    virtual Component* getOwner();

    // Operation table methods
    int setOperationTable(Table& table);
    int solve(TSDate& cur_date);  // Internal implementation 
    int interpolateFlow(double elevation, TSDate& date, double& flow);

private:
    int initialize();
    WaterPump* _owner;
    Table _elev_flow_tbl;  // Elevation vs Flow lookup table
    Table _date_flow_tbl;  // Date vs Flow lookup table  
    double _minFlow;       // Minimum flow rate
    double _maxFlow;       // Maximum flow rate
    bool _interpolateAll;  // Whether to interpolate between all values
};

#endif