//------------------------------------------------------------------------------
// SetFiroRbfRelease::solveMethod - Solver for the SetFiroRbfRelease method.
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
#include "SetFiroRbfRelease.h"
#include "ResJSys.h"

int SetFiroRbfRelease ::solveMethod(TSDate &cur_date, int isPrimarySolution,
									double **group_val)
{
	char routine[] = "(SetFiroRbfRelease::solveMethod) -";

	double rel_value;
	double elev_value;
	double max_release;

	double max_pool_elevation;
	double min_pool_elevation;
	double max_Storage;
	double min_Storage;
	double normalized_month;
	double normalized_elevation;
	double normalized_diff_between_forecast_and_historical_inflow;

	double historical_inflow;
	double forecast_inflow;
	double diff_between_forecast_and_historical_inflow;
	double min_diff_between_forecast_and_historical_inflow;
	double max_diff_between_forecast_and_historical_inflow ;

	int counter = 0;
	TSDate prev_date = _owner->_prev_date;

	// Set _Active to 1
	_Active = 1;
	std::cerr << "say hi if this is changing " << "hi" << std::endl;
	std::cerr << "PREVIOUS date = " << prev_date.toString() << std::endl;
	std::cerr << "current date = " << cur_date.toString() << std::endl;
	std::cerr << "current month = " << cur_date.getMonth() << std::endl;
	std::cerr << "Reservoir Id = " << _owner->getID() << std::endl;
	std::cerr << "Reservoir Total Inflow = " << _owner->getTotalInflow(cur_date) << std::endl;

	//  historical_inflow = _owner->getTotalInflowForecastFromHistorical(cur_date);
	//  forecast_inflow = _owner->getTotalInflowForecast(cur_date);
	// std::cerr << "Historical Inflow = " << historical_inflow << std::endl;
	// std::cerr << "Forecast Inflow = " << forecast_inflow << std::endl;

	// std::cerr << "Reservoir max_release = " << max_release << std::endl;
	// std::cerr << "Reservoir min_release = " << min_release << std::endl;
	// max_release = _owner->_elev_stor_tbl.getMax(1) / 100.0;
	max_pool_elevation = (double)_owner->_elev_stor_tbl.getMax(0);
	min_pool_elevation = (double)_owner->_elev_stor_tbl.getMin(0);
	// max_Storage = (double)_owner->_elev_stor_tbl.getMax(1);
	// min_Storage = (double)_owner->_elev_stor_tbl.getMin(1);
	// //
	// std::cerr << "Reservoir max_Storage = " << max_Storage << std::endl;
	// std::cerr << "Reservoir min_Storage = " << min_Storage << std::endl;

	// std::cerr << "current day = " << cur_date.getDay() << std::endl;
	// std::cerr << "current hour = " << cur_date.getHour() << std::endl;
	// std::cerr << "current minute = " << cur_date.getMinute() << std::endl;

	// the elevation value should be obtrained from the storage-elevation table and be based on the strorage
	//  and not from the observed elevation values read from the time series as is the current case.

	std::cerr << "Reservoir max_pool_elevation = " << max_pool_elevation << std::endl;
	std::cerr << "Reservoir min_pool_elevation= " << min_pool_elevation << std::endl;
	// std::cerr << "why isn't you updating? " << std::endl;
	std::cerr << "RFV elev = " << _rbf_elev->getDataValue(cur_date) << std::endl;
	std::cerr << "_Rmin = " << _Rmin << std::endl;
	std::cerr << "_initialVolume = " << _initialVolume << std::endl;

	for (auto p : _table)
	{
		if (counter == 0)
		{

			max_release = p.R;
			std::cerr << counter << "          " << p.R << ' ' << std::endl;
		}
		else
		{
			std::cerr << counter << "          " << p.R << ' ' << std::endl;
			std::cerr << ' ' << p.t00 << ' ' << p.tr0 << ' ' << p.l00 << ' ' << p.lr0 << std::endl;
			std::cerr << ' ' << p.t01 << ' ' << p.tr1 << ' ' << p.l01 << ' ' << p.lr1 << std::endl;
			std::cerr << ' ' << p.t02 << ' ' << p.tr2 << ' ' << p.l02 << ' ' << p.lr2 << std::endl;
			counter++;
		}
	}

	// rel_value = max_rel*RBFRelease(_rbf_elev->getDataValue(cur_date),cur_date.getMonth());
	// the following line would be wrong in a simulation excercise with new rules as the release amount should be dynamically adjusted based on the reservoir level
	// elev_value = _rbf_elev->getDataValue(cur_date);

	// a correct line would be:
	// elev_value = _owner->_prevPool;
	elev_value = (double)_owner->_prevPool;
	std::cerr << "previous elevation = " << elev_value << std::endl;
	std::cerr << "current month = " << cur_date.getMonth() << std::endl;
	// rel_value = RBFRelease((elev_value - min_pool_elevation) / (max_pool_elevation - min_pool_elevation), (cur_date.getMonth() - 0) / (12 - 0), max_release);

	// rememeber we need a number of days from the begining of the year to the current day
	// the following line will be replaced by the actual calculation of the number of days from the beginning of the year to the current day

	// the following assignments are temporary
	// these should be read as a time series with the min and max difference between the forecast and historical inflow
	// for each time step
	// this will allow consideration of the forecast models skill at different seasons/months and days
	min_diff_between_forecast_and_historical_inflow = 1;
	max_diff_between_forecast_and_historical_inflow = 100;
	normalized_month = ((double)cur_date.getMonth() - 0.0) / (12.0 - 0.0);
	normalized_elevation = (elev_value - min_pool_elevation) / (max_pool_elevation - min_pool_elevation);
	
	normalized_diff_between_forecast_and_historical_inflow = (diff_between_forecast_and_historical_inflow - min_diff_between_forecast_and_historical_inflow) / (max_diff_between_forecast_and_historical_inflow - min_diff_between_forecast_and_historical_inflow);
	std::cerr << "normalized_elevation = " << normalized_elevation << std::endl;
	std::cerr << "normalized_month = " << normalized_month << std::endl;
	std::cerr << "normalized_diff_between_forecast_and_historical_inflow = " << normalized_diff_between_forecast_and_historical_inflow << std::endl;
 
	rel_value = FiroRBFRelease(normalized_elevation, normalized_month, normalized_diff_between_forecast_and_historical_inflow);
	std::cerr<< "release = " << rel_value << std::endl;

	if (rel_value == MISSING)
	{
		// This should not happen, but . . .
		/* AVCP PrintWarning( 1, routine, */
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
										 "%s (%s) - Value returned from a SetRbfRel"
										 " time series is MISSING - Setting to minimum "
										 "release.",
										 warnStr, routine);
		rel_value = _owner->_min_release;
	}

	// Check to see that this release is reasonable...
	else if (rel_value < _owner->_min_release)
	{
		/* AVCP PrintWarning( 1, routine, */
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
										 "%s (%s) - SetFiroRbfRelease %s on %s produced "
										 "release that is less than the reservoir's minimum release "
										 "(%f < %f). Setting release to minimum release.",
										 warnStr, routine, _id, _owner->_id, rel_value,
										 _owner->_min_release);

		rel_value = _owner->_min_release;
	}

	// What is set depends on who ( a ComboMethod or a non-Combo method )
	// called this function.
	if (!group_val)
	{
		_owner->_release = rel_value;
	}
	else
	{
		*group_val[0] = rel_value;
		//		return( STATUS_SUCCESS );
	}

	/* AVCP PrintDebug( 5, routine */
	if (getFewsDebugFlag() > 9)
	{
		logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
										 "(%s) - Setting outflow for %s to %f on %s.", routine,
										 _owner->_id, rel_value, cur_date.toString());
	}

	return (STATUS_SUCCESS);

	/*  ==============  Statements containing RCS keywords:  */
	/*  ===================================================  */

	/*  ==============  Statements containing RCS keywords:  */
	{
		static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetFiroRbfRelease_solveMethod.cxx,v $";
		static char rcs_id2[] = "$Id: SetFiroRbfRelease_solveMethod.cxx,v 1.2 2006/10/26 15:11:54 hsu Exp $";
	}
	/*  ===================================================  */
}

double SetFiroRbfRelease::FiroRBFRelease(double const &elev, double const &month, double const &forecast_diff) const
{
	double release = 0.0;
	double sum_of_weights = 0.0;
	double min_release = MISSING;
	double max_release = 0.0;
	double threshold_1 = 0.0;
	double threshold_2 = 0.0;
	// double threshold_3 = 0.0;

	int counter = 0;
	std::cerr << "inputs to RBFRelease " << std::endl;
	std::cerr << "elev = " << elev << std::endl;
	std::cerr << "month = " << month << std::endl;
	for (const auto &p : _table)
	{
		if (counter == 0)
		{
			max_release = p.R;
			threshold_1 = p.t00;
			threshold_2 = p.tr0;
			// threshold_3 = p.l00;
			std::cerr << " max_release = " << max_release << std::endl;

			std::cerr << " threshold_1 = " << threshold_1 << std::endl;
			std::cerr << " threshold_2 = " << threshold_2 << std::endl;
			// std::cerr << " threshold_3 = " << threshold_3 << std::endl;
			counter++;
		}
		else
		{
			std::cerr << counter << "          " << p.R << ' ' << std::endl;
			std::cerr << ' ' << p.t00 << ' ' << p.tr0 << ' ' << p.l00 << ' ' << p.lr0 << std::endl;
			std::cerr << ' ' << p.t01 << ' ' << p.tr1 << ' ' << p.l01 << ' ' << p.lr1 << std::endl;
			std::cerr << ' ' << p.t02 << ' ' << p.tr2 << ' ' << p.l02 << ' ' << p.lr2 << std::endl;


			sum_of_weights += p.R;
			counter++;
		}
	}
	std::cerr << "sum_of_weights= " << sum_of_weights << std::endl;
	counter = 0;
	for (const auto &p : _table)
	{
		if (counter == 0)
		{
			counter++;
		}
		else
		{
			// release += (p.R/sum_of_weights) * std::exp(-1 * (std::pow(month - p.t0, 2) / p.tr +
			// 								std::pow(elev - p.l0, 2) / p.lr));
			if (forecast_diff < threshold_1)
			{
				// assume this is drought
				release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t00) / p.tr0), 2) + std::pow(((elev - p.l00) / p.lr0), 2)));
				counter++;
			}
			else if (forecast_diff < threshold_1 && forecast_diff < threshold_2)
			{
				//assume this is normal condition
    //                 std::cerr << "in second else if " << std::endl;{
				release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t01) / p.tr1), 2) + std::pow(((elev - p.l01) / p.lr1), 2)));
				counter++;
			}
			else{
				// assume this is flood condition
				release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t02) / p.tr2), 2) + std::pow(((elev - p.l02) / p.lr2), 2)));
				counter++;
			}

		}
	}
	// std::cerr << " release , _Rmin, max(release, _Rmin) = " << release << "   " << _Rmin << "   " << std::max(release, _Rmin) << std::endl;
	// return std::max(release, _Rmin);
	return release;
}
