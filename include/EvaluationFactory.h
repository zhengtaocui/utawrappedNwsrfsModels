//------------------------------------------------------------------------------
// EvaluationFactory - abstract class for Evaluation factory
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	(1)This class basically defines an interface for the factory.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
//
//
#ifndef EvaluationFactory_INCLUDED
#define EvaluationFactory_INCLUDED

#include <memory>
#include "Evaluation.h"

enum class MetricType{
	Reliability,
	Resilience,
	RMSE,
};

// AbstractFactory
class EvaluationFactory {
public:
    virtual std::unique_ptr<Evaluation> createEvaluation() const = 0;
    virtual EvaluationFactory* clone() const = 0;
};

#endif
