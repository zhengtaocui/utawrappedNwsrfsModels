# Evaluation Factory Registry System

## Overview
The EvaluationFactoryRegistry implements a singleton pattern to manage metric factories centrally. It provides a type-safe way to create evaluation metrics at runtime.

## Class Details

### EvaluationFactoryRegistry Class
Located in `src/model_evaluation/EvaluationFactoryRegistry.cxx`

#### Key Features
- Singleton pattern implementation
- Thread-safe factory registration
- Type-safe metric creation

#### Methods
- `getInstance()`: Returns the singleton instance
- `registerFactory()`: Registers a new metric factory
- `getFactory()`: Retrieves a factory by metric type

## Usage Example
```cpp
// Get registry instance
auto& registry = EvaluationFactoryRegistry::getInstance();

// Register factories
registry.registerFactory(MetricType::RMSE, std::make_unique<RMSEFactory>());
registry.registerFactory(MetricType::Reliability, std::make_unique<ReliabilityFactory>());

// Create metric instance
auto factory = registry.getFactory(MetricType::RMSE);
auto metric = factory->createEvaluation();
```

## Error Handling
- Returns nullptr when requesting non-existent factory type
- Thread-safe registration and factory retrieval