//------------------------------------------------------------------------------
// ReservoirPerformance - Derived class for Performances that only act on reservoir
//			components.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 22 Apr 1998	Daniel K. Weiler, Riverside Technology, inc
//					Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------

#ifndef ReservoirPerformance_INCLUDED
#define ReservoirPerformance_INCLUDED
#include "ReservoirPerformance.h"
#include "PerformanceMetric.h"
#include "Reservoir.h"

class ReservoirPerformance : public PerformanceMetric
{
public:
	ReservoirPerformance( Reservoir* );			// Default constructor.

	ReservoirPerformance( const ReservoirPerformance&, Reservoir* );	
						// Copy constructor.

	virtual ~ReservoirPerformance();		// Default destructor.

	ReservoirPerformance* copy( Component* ) = 0;

	Reservoir*      getOwner();     // returns _owner

	virtual int solvePerformance_Max( TSDate&, int, double** = NULL ) = 0;

	virtual int print( FILE* ) = 0;

	virtual int freeDataSpace() = 0;

private:
	int initialize();

protected:
	Reservoir* 	_owner;
};

#endif
