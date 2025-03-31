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

int SetFiroRbfRelease::solveMethod(TSDate &cur_date, int isPrimarySolution,
                                  double **group_val)
{
    char routine[] = "SetFiroRbfRelease::solveMethod";
    double rel_value;
    double elev_value;
    double max_release;
    double max_pool_elevation;
    double min_pool_elevation;
    double max_Storage;
    double min_Storage;
    double normalized_month;
    double normalized_elevation;
    double normalized_inflow;
    double inflow;

    // Set _Active to 1
    _Active = 1;

    // Get current inflow
    inflow = _owner->getTotalInflow(cur_date);
    if (inflow == MISSING) {
        if (getFewsDebugFlag() > 0) {
            logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                "%s (%s) - Reservoir %s is solving using an inflow value of 0 for time step %s.",
                warnStr, routine, _owner->_id, cur_date.toString());
        }
        inflow = 0.0;
    }

    // Get elevation bounds from elevation-storage table
    max_pool_elevation = _owner->_elev_stor_tbl.getMax(0);
    min_pool_elevation = _owner->_elev_stor_tbl.getMin(0);

    // Use beginning-of-timestep elevation for RBF calculation
    elev_value = _owner->_prevPool; 
    
    // Calculate normalized month (0-1)
    normalized_month = ((double)cur_date.getMonth() - 1.0) / 12.0;

    // Calculate normalized elevation (0-1) 
    normalized_elevation = (elev_value - min_pool_elevation) / (max_pool_elevation - min_pool_elevation);

    // Calculate normalized inflow (0-1)
    // For now use a simple ratio against some reference value
    // This could be enhanced later to use actual forecast data
    double reference_inflow = 1000.0; // Example reference value in cfs
    normalized_inflow = inflow / reference_inflow;
    if (normalized_inflow > 1.0) normalized_inflow = 1.0;
    if (normalized_inflow < 0.0) normalized_inflow = 0.0;

    // Calculate release using RBF
    rel_value = FiroRBFRelease(normalized_elevation, normalized_month, normalized_inflow);

    if (rel_value == MISSING)
    {
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
            "%s (%s) - RBF calculation returned MISSING value.", 
            warnStr, routine);
        rel_value = 0.0;
    }

    // Only set the _owner release if this is not being called by a ComboMethod
    if (!group_val)
    {
        _owner->_release = rel_value;
    }
    else
    {
        *group_val[0] = rel_value;
    }

    if (getFewsDebugFlag() > 9)
    {
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
            "(%s) - Setting release on %s to %f.", 
            routine, _owner->_id, rel_value);
    }

    return (STATUS_SUCCESS);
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
