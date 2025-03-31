//------------------------------------------------------------------------------
// SetRbfRelease - Object containing all SetRbfRelease scheme information.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 12 Feb 2004  James R. VanShaar, RTi  Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------

#ifndef SetFiroRbfRelease_INCLUDED
#define SetFiroRbfRelease_INCLUDED

#include <vector>
#include "resj/Table.h"
#include "ReservoirMethod.h"
#include "ReferencedMatrix.h"
#include "HourTS.h"

struct FiroRBFParams
{
    static const int NCOLFiroRBFPARAMS = 13;
    double R, t00, tr0, l00, lr0, t01, tr1, l01, lr1, t02, tr2, l02, lr2;
};

class SetFiroRbfRelease : public ReservoirMethod 
{
public:
    SetFiroRbfRelease(Reservoir *); // Default constructor
    SetFiroRbfRelease(const SetFiroRbfRelease &, Reservoir *); // Copy constructor
    virtual ~SetFiroRbfRelease(); // Destructor

    int construct(char**, int); // Called from the System parse routine to build release TSs
    SetFiroRbfRelease *copy(Component *); // Calls copy constructor
    int freeDataSpace();
    int initialize(); // Initialize data members
    int print(FILE*); // Prints info
    int solveMethod(TSDate&, int, double** = NULL); // Solver
    void setInactiveState(); // Resets continuation variables
    int setCOstring(); // Prepares carryover string for CO array sizing
    int setCOstring(TSDate&); // Adds carryover string to ResJSys array
    int transferCO(Method * methOLD, char * cOLD, char * cNEW); // Transfers carryover

private:
    double FiroRBFRelease(double const &elev, double const &month, double const &historical_forecast_diff) const;
    int buildTable(char**, int);

    HourTS* _rbf_elev;  // Input elevation time series
    double _initialVolume;
    double _Rmin;
    std::vector<FiroRBFParams> _table;
    double _tableConv;
    int _isCopy;
};

#endif
