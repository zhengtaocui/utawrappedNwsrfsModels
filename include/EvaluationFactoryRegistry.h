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
#ifndef EvaluationFactoryRegistry_INCLUDED
#define EvaluationFactoryRegistry_INCLUDED

#include <memory>
#include <unordered_map>
#include "EvaluationFactory.h"

// This is singleton class.
class EvaluationFactoryRegistry {
public:
    static EvaluationFactoryRegistry& getInstance();

    void registerFactory(MetricType type, 
		    std::unique_ptr<EvaluationFactory> factory);

    std::unique_ptr<EvaluationFactory> getFactory(MetricType type) const;

private:
    EvaluationFactoryRegistry() = default;
    std::unordered_map<MetricType, std::unique_ptr<EvaluationFactory>> factories;
};

#endif

