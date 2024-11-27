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

#ifndef calcPerformanceMax_INCLUDED
#define calcPerformanceMax_INCLUDED

#include <vector>
#include "resj/Table.h"
#include "ReservoirPerformance.h"
#include "ReferencedMatrix.h"

struct FiroRBFParams
{
	static const int NCOLFiroRBFPARAMS = 13;
	double R, t00, tr0, l00, lr0, t01, tr1, l01, lr1, t02, tr2, l02, lr2;
};

class calcPerformanceMax : public ReservoirPerformance 
{
public:
	calcPerformanceMax(Reservoir *); // Default constructor

	calcPerformanceMax(const calcPerformanceMax &, Reservoir *);
	// Copy constructor

	virtual ~calcPerformanceMax(); // Destructor

	int construct( char**, int );
					// Called from the System
					// parse routine to build the 
					// release TSs

	calcPerformanceMax *copy(Component *); // Calls copy constructor.

	int freeDataSpace();

	int initialize();		// Initialize data members

	int print( FILE* );		// Prints SetRbfRelease info.

	int solvecalcPerformance_Max(TSDate &, int, double ** = NULL);
	// Solver

	void setInactiveState();	// Resets any variables which represent
					// a continuation of method activity 
					// from the previous time step

	int setCOstring();	// Prepares carryover string for original 
				// parameter input and CO array sizing

	int setCOstring(TSDate&);	// Prepares adds carryover string to the
					// ResJSys carryover array

	// int transferCO ( Method * methOLD, char * cOLD, char * cNEW );
					// Transfers carryover given
					// the new method and the 
					// old and new related portions of the 
					// carryover strings

	int		_isCopy;	// Tracks copies.
	
private:
	double calcPerformance_Max(double const &elev, double const &month, double const &historical_forecast_diff) const;

	// int buildTable(char **, int);

	HourTS*		_rbf_elev;	// input elevation TS.
					//
	double		_initialVolume;	// Initial_volume
					//
	double		_Rmin;	        // Rmin
					//
	std::vector<FiroRBFParams> _table; // The  RBF Release params

	double _tableConv; // Coversion for column indexes.

};

#endif
