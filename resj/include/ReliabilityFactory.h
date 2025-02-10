//------------------------------------------------------------------------------
// ReliabilityFactory - the Reliability factory 
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This class basically defines the Reliability factory.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
//
//
#ifndef ReliabilityFactory_INCLUDED
#define ReliabilityFactory_INCLUDED

#include "EvaluationFactory.h"

class ReliabilityFactory : public EvaluationFactory {
public:
    std::unique_ptr<Evaluation> 
	            createEvaluation() const override;
    ReliabilityFactory* clone() const override;
};

#endif
