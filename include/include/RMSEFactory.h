//------------------------------------------------------------------------------
// RMSEFactory - the RMSE factory 
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This class basically defines the RMSE factory.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
//
//
#ifndef RMSEFactory_INCLUDED
#define RMSEFactory_INCLUDED

#include "EvaluationFactory.h"
#include "RMSE.h"

class RMSEFactory : public EvaluationFactory {
public:
    std::unique_ptr<Evaluation> 
	            createEvaluation() const override;
    RMSEFactory* clone() const override;
};

#endif
