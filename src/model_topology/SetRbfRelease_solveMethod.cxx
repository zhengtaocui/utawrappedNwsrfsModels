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

	double rel_value;
	double elev_value;
	double max_release;
	double max_pool_elevation;
	double min_pool_elevation;
	double normalized_month;
	double normalized_elevation;

	int counter = 0;
	TSDate prev_date = _owner->_prev_date;

	// Set _Active to 1
	_Active = 1;

	// Get pool elevation bounds from storage-elevation table
	max_pool_elevation = (double)_owner->_elev_stor_tbl.getMax(0);
	min_pool_elevation = (double)_owner->_elev_stor_tbl.getMin(0);

	// Use beginning-of-timestep elevation (_prevPool) to make decisions
	elev_value = (double)_owner->_prevPool;

	// Calculate normalized values for RBF function
	normalized_month = ((double)cur_date.getMonth() - 0.0) / (12.0 - 0.0);
	normalized_elevation = (elev_value - min_pool_elevation) / (max_pool_elevation - min_pool_elevation);

	// Calculate release using RBF function 
	rel_value = RBFRelease(normalized_elevation, normalized_month);

	// Apply minimum release constraint
	if( rel_value == MISSING ) {
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
			"%s (%s) - Value returned from a SetRbfRel"
			" time series is MISSING - Setting to minimum "
			"release.", warnStr, routine );
		rel_value = _owner->_min_release;
	}
	else if( rel_value < _owner->_min_release ) {
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
			"%s (%s) - SetRbfRelease %s on %s produced "
			"release that is less than the reservoir's minimum release "
			"(%f < %f). Setting release to minimum release.",
			warnStr, routine, _id, _owner->_id, rel_value, 
			_owner->_min_release );

		rel_value = _owner->_min_release;
	}

	// Set the release value
	if( !group_val ) {
		_owner->_release = rel_value; 
	}
	else {
		*group_val[0] = rel_value;
	}

	if( getFewsDebugFlag() > 9 ) {
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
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

double SetRbfRelease::RBFRelease( double const& elev, double const& month ) const
{
    double release = 0.0;
	double sum_of_weights = 0.0;
	double min_release = MISSING;
	double max_release = 0.0;

	int counter = 0;
	std::cerr << "inputs to RBFRelease "  << std::endl;
	std::cerr << "elev = " << elev << std::endl;
	std::cerr << "month = " << month << std::endl;
	for (const auto &p : _table)
	{
		if (counter == 0)
		{
			max_release = p.R;
			std::cerr << " max_release = " << max_release << std::endl;
			counter++;
		}
		else
		{
			sum_of_weights += p.R;
			counter++;
		}

		
	}
	std::cerr << "sum_of_weights= " << sum_of_weights << std::endl;
	counter = 0;
	for (const auto &p : _table)
    {
		if (counter == 0) {
			counter++;
		}
		else {
			// release += (p.R/sum_of_weights) * std::exp(-1 * (std::pow(month - p.t0, 2) / p.tr +
			// 								std::pow(elev - p.l0, 2) / p.lr));
			release += max_release*(p.R / sum_of_weights) * std::exp(
															   -1 * (std::pow(
																		 ((month - p.t0) / p.tr), 2) +
																	 std::pow(
																		 ((elev - p.l0) / p.lr), 2)));
			counter++;
		}



	
    }
	// std::cerr << " release , _Rmin, max(release, _Rmin) = " << release << "   " << _Rmin << "   " << std::max(release, _Rmin) << std::endl;
	// return std::max(release, _Rmin);
	return release;
}

