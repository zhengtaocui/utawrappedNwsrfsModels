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
	
	SetRbfRelease( Reservoir* );	// Default constructor

	SetRbfRelease( const SetRbfRelease&, Reservoir* );
					// Copy constructor

	virtual ~SetRbfRelease();		// Destructor

	int construct( char**, int );
					// Called from the System
					// parse routine to build the 
					// release TSs

	SetRbfRelease* copy( Component* );     // Calls copy constructor.

	int freeDataSpace();

	int initialize();		// Initialize data members

	int print( FILE* );		// Prints SetRbfRelease info.

	int solveMethod( TSDate&, int, double** = NULL );		
					// Solver

	void setInactiveState();	// Resets any variables which represent
					// a continuation of method activity 
					// from the previous time step

	int setCOstring();	// Prepares carryover string for original 
				// parameter input and CO array sizing

	int setCOstring(TSDate&);	// Prepares adds carryover string to the
					// ResJSys carryover array

	int transferCO ( Method * methOLD, char * cOLD, char * cNEW );
					// Transfers carryover given
					// the new method and the 
					// old and new related portions of the 
					// carryover strings

	int		_isCopy;	// Tracks copies.
	
private:

	double RBFRelease( double const& elev, double const& month ) const;

        int buildTable( char**, int );

	HourTS*		_rbf_elev;	// input elevation TS.
					//
	double		_initialVolume;	// Initial_volume
					//
	double		_Rmin;	        // Rmin
					//
	std::vector< RBFParams > _table; // The  RBF Release params

        double      _tableConv;            // Coversion for column indexes.

};

#endif
