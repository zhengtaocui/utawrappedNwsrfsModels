//------------------------------------------------------------------------------
// RMSE - Performance Metric RMSE
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This calculates the RMSE.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------

#include <stdexcept>
#include <algorithm>
#include <cmath>
#include "RMSE.h"

RMSE::RMSE(void){}

RMSE::~RMSE(void){}

std::string RMSE::toString() const // Routine used to print out the 
{
     return std::string( "Calculate RMSE" );
}

float RMSE::calculate( std::vector<float> const& deficits ) const
{
  throw std::runtime_error("Cannot calculate RMSE  with one aregument"); 
}
float RMSE::calculate( std::vector<float> const& simulated,
                                 std::vector<float> const& observed ) const
{
    if (simulated.size() != observed.size())
    {
        throw std::runtime_error("Simulated and observed data must have the same size for RMSE calculation");
    }

    float sum_squared_diff = 0.0;
    for (size_t i = 0; i < simulated.size(); ++i)
    {
        float diff = simulated[i] - observed[i];
        sum_squared_diff += diff * diff;
    }

    return std::sqrt(sum_squared_diff / simulated.size());
}

