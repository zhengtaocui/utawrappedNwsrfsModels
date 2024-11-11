//------------------------------------------------------------------------------
// SetRbfRelease::solveMethod - Solver for the SetRbfRelease method.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 16 Feb 2004	James R. VanShaar,	Riverside Technology, inc
//					Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------
#include <cmath>
#include "resj_main.h"
#include "SetRbfRelease.h"
#include "ResJSys.h"


int SetRbfRelease :: solveMethod( TSDate& cur_date, int isPrimarySolution,
	double** group_val )
{
	char routine[] = "(SetRbfRelease::solveMethod) -";

	double rel_value = MISSING;

	TSDate prev_date = _owner->_prev_date;

	// Set _Active to 1
	_Active = 1;

        std::cerr << "current date = " << cur_date.toString() << std::endl;
        std::cerr << "current month = " << cur_date.getMonth() << std::endl;
	std::cerr << "RFV elev = " << _rbf_elev->getDataValue( cur_date ) << std::endl;
        std::cerr << "_Rmin = " << _Rmin << std::endl;
        std::cerr << "_initialVolume = " << _initialVolume << std::endl;
        std::cerr << "_table: = " << std::endl;
	for ( auto p : _table )
	{
            std::cerr << "          " << p.R << ' ' << p.t0 << ' ' 
		      << p.tr << ' ' << p.l0 << ' ' << p.lr << std::endl;
	}

	rel_value =  RBFRelease( _rbf_elev->getDataValue( cur_date ),
			                           cur_date.getMonth() );
	std::cerr << "release = " << rel_value << std::endl;

	if( rel_value == MISSING ) {
		// This should not happen, but . . .
		/* AVCP PrintWarning( 1, routine, */
		logMessageWithArgsAndExitOnError( DEBUG_LEVEL,
		"%s (%s) - Value returned from a SetRbfRel"
		" time series is MISSING - Setting to minimum "
		"release.", warnStr, routine );
		rel_value = _owner->_min_release;
	}

	// Check to see that this release is reasonable...
	else if( rel_value < _owner->_min_release ) {
		/* AVCP PrintWarning( 1, routine, */
	        logMessageWithArgsAndExitOnError( DEBUG_LEVEL,
		"%s (%s) - SetRbfRelease %s on %s produced "
		"release that is less than the reservoir's minimum release "
		"(%f < %f). Setting release to minimum release.",
		warnStr, routine, _id, _owner->_id, rel_value, 
		_owner->_min_release );

		rel_value = _owner->_min_release;
	}

	// What is set depends on who ( a ComboMethod or a non-Combo method )
	// called this function.
	if( !group_val ) {
		_owner->_release = rel_value; 
	}
	else {
		*group_val[0] = rel_value;
//		return( STATUS_SUCCESS );
	}

	/* AVCP PrintDebug( 5, routine */
	if( getFewsDebugFlag() > 9 )
	{
	   logMessageWithArgsAndExitOnError( DEBUG_LEVEL, 
	   "(%s) - Setting outflow for %s to %f on %s.", routine,
	   _owner->_id, rel_value, cur_date.toString() );
	}

	return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetRbfRelease_solveMethod.cxx,v $";
 static char rcs_id2[] = "$Id: SetRbfRelease_solveMethod.cxx,v 1.2 2006/10/26 15:11:54 hsu Exp $";}
/*  ===================================================  */

}

double SetRbfRelease::RBFRelease( double const& elev, int const& month ) const
{
    double release = 0.0;
    for (const auto &p : _table)
    {
        release += p.R * std::exp(-1 * (std::pow(month - p.t0, 2) / p.tr +
                                        std::pow(elev - p.l0, 2) / p.lr));
	std::cerr << "RBFRelease: release = " << release << std::endl;
    }
    return std::max(release, _Rmin);
}

