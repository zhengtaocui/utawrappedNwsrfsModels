//------------------------------------------------------------------------------
// ReachPerformance - Derived class for Performances that only act on reservoir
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

#ifndef ReachPerformance_INCLUDED
#define ReachPerformance_INCLUDED

#include "PerformanceMetric.h"
#include "PerformanceMetric.h"
#include "Reach.h"

class ReachPerformance : public PerformanceMetric
{
public:
	ReachPerformance( Reach* );			// Default constructor.

	ReachPerformance( const ReachPerformance&, Reach* );	
						// Copy constructor.

	virtual ~ReachPerformance();		// Default destructor.

	ReachPerformance* copy( Component* ) = 0;

	Reach*      getOwner();     // returns _owner

	virtual int solvePerformance( TSDate&, int, double** = NULL ) = 0;

	virtual int print( FILE* ) = 0;

	virtual int freeDataSpace() = 0;

private:
	int initialize();

protected:
	Reach* 	_owner;
};

#endif
