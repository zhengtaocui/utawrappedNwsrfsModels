
#include "EvaluationFactoryRegistry.h"

EvaluationFactoryRegistry& EvaluationFactoryRegistry::getInstance() {
        static EvaluationFactoryRegistry instance;
        return instance;
}

void EvaluationFactoryRegistry::registerFactory(MetricType type, 
		    std::unique_ptr<EvaluationFactory> factory) {

        factories[type] = move(factory);
}

std::unique_ptr<EvaluationFactory> 
           EvaluationFactoryRegistry::getFactory(MetricType type) const {
        auto it = factories.find(type);
        if (it != factories.end()) {
            return std::unique_ptr<EvaluationFactory>(it->second->clone());
        }
        return nullptr;
}

