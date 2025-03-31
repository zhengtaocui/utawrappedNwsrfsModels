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

#ifndef SetRbfRelease_INCLUDED
#define SetRbfRelease_INCLUDED

#include <vector>
#include "resj/Table.h"
#include "ReservoirMethod.h"
#include "ReferencedMatrix.h"

struct RBFParams
{
	static const int NCOLRBFPARAMS = 5;
        double R, t0, tr, l0, lr;
};

class SetRbfRelease : public ReservoirMethod 
{
public:
    SetRbfRelease(Reservoir *); // Default constructor
    SetRbfRelease(const SetRbfRelease &, Reservoir *); // Copy constructor
    virtual ~SetRbfRelease(); // Destructor

    int construct(char**, int); // Called from System parse routine to build release TSs
    SetRbfRelease *copy(Component *); // Calls copy constructor
    int freeDataSpace();
    int initialize(); // Initialize data members
    int print(FILE*); // Prints info
    int solveMethod(TSDate&, int, double** = NULL); // Solver
    void setInactiveState(); // Resets continuation variables
    int setCOstring(); // Prepares carryover string for CO array sizing
    int setCOstring(TSDate&); // Adds carryover string to ResJSys array
    int transferCO(Method * methOLD, char * cOLD, char * cNEW); // Transfers carryover

private:
    double RBFRelease(double const &elev, double const &month) const;
    int buildTable(char**, int);

    HourTS* _rbf_elev;  // Input elevation time series
    double _initialVolume;
    double _Rmin;
    std::vector<RBFParams> _table;
    double _tableConv;
    int _isCopy;        // Track if this is a copy
};

#endif
