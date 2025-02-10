//------------------------------------------------------------------------------
// Reliability - Performance Metric reliability
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This calculates the reliability.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------

#include <stdexcept>
#include <algorithm>
#include "Reliability.h"

Reliability::Reliability(void){}

Reliability::~Reliability(void){}

std::string Reliability::toString() const // Routine used to print out the 
{
     return std::string( "Calculate reliability" );
}

float Reliability::calculate( std::vector<float> const& deficits ) const
{
    return 1.0 - (std::count_if(deficits.begin(), deficits.end(),
			    [](float d)
                                { return d > 0; }) /
			      static_cast<float>(deficits.size()));
}
float Reliability::calculate( std::vector<float> const& ts1,
                                 std::vector<float> const& ts2 ) const
{
  throw std::runtime_error("Cannot calculate Reliability with two areguments"); 
}

