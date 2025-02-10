//------------------------------------------------------------------------------
// RMSE - Performance Metric RMSE
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This calculates the RMSE.
//------------------------------------------------------------------------------
// History:
// 
// 2 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
#ifndef RMSE_INCLUDED
#define RMSE_INCLUDED

#include "Evaluation.h"

class RMSE : public Evaluation
{
public:
        RMSE(void);
	virtual ~RMSE(void) override;	// This forces chaining of the 

	std::string toString() const override;
        float calculate( std::vector<float> const& ts ) const override;
        float calculate( std::vector<float> const& ts1,
			 std::vector<float> const& ts2 ) const override;

};

#endif
