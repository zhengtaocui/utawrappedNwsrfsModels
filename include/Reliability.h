//------------------------------------------------------------------------------
// Reliability - Performance Metric reliability
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This calculates the reliability.
//------------------------------------------------------------------------------
// History:
// 
// 2 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
#ifndef Reliability_INCLUDED
#define Reliability_INCLUDED

#include "Evaluation.h"

class Reliability : public Evaluation
{
public:
        Reliability(void);
	virtual ~Reliability(void) override;	// This forces chaining of the 

	std::string toString() const override;
        float calculate( std::vector<float> const& ts ) const override;
        float calculate( std::vector<float> const& ts1,
			 std::vector<float> const& ts2 ) const override;

};

#endif
