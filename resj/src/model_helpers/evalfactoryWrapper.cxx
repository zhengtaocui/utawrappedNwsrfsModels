#include <iostream>
#include <algorithm>
#include <memory>
#include <numeric>
#include <cstring>
#include "resj_main.h"
#include "evalfactoryWrapper.h"
#include "RegularTSHelper.h"
#include "Evaluation.h"
#include "EvaluationFactory.h"
#include "EvaluationFactoryRegistry.h"
#include "ReliabilityFactory.h"
#include "RMSEFactory.h"

void evalfactoryWrapper()
{
   std::cerr << "Entering evalfactoryWrapper" << std::endl;
   // create the factory registry
   EvaluationFactoryRegistry &registry = EvaluationFactoryRegistry::getInstance();
   // add the reliability factory to the registry
   registry.registerFactory(MetricType::Reliability,
                            std::make_unique<ReliabilityFactory>());

   // add the RMSE factory to the registry
   registry.registerFactory(MetricType::RMSE,
                            std::make_unique<RMSEFactory>());

   // retrieve the reliability factory from the registry
   MetricType reliab_type = MetricType::Reliability;
   std::unique_ptr<EvaluationFactory> reliab_factory =
       registry.getFactory(reliab_type);

   // retrieve the RMSE factory from the registry
   MetricType rmse_type = MetricType::RMSE;
   std::unique_ptr<EvaluationFactory> rmse_factory =
       registry.getFactory(rmse_type);

   // makes the reliability object
   std::unique_ptr<Evaluation> reliab_metric =
       reliab_factory->createEvaluation();
   std::cerr << "Metric: " << reliab_metric->toString() << std::endl;

   // makes the RMSE object
   std::unique_ptr<Evaluation> rmse_metric =
       rmse_factory->createEvaluation();
   std::cerr << "Metric: " << rmse_metric->toString() << std::endl;
   std::cerr << "Exiting evalfactoryWrapper" << std::endl;
}
