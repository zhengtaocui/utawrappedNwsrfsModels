# Reservoir Operation Test Suite

This test suite provides comprehensive testing for the reservoir operation classes, with particular focus on RBF (Radial Basis Function) and FIRO (Forecast Informed Reservoir Operations) functionality.

## Overview

The test suite consists of the following main components:

1. SetRbfReleaseTests - Tests for basic RBF-based release operations
2. SetFiroRbfReleaseTests - Tests for FIRO-enhanced RBF release operations
3. Mock classes and utilities for testing

## Test Files Structure

```
test/
├── SetRbfReleaseTests.cpp      - Basic RBF release tests
├── SetFiroRbfReleaseTests.cpp  - FIRO-enhanced RBF tests  
├── mock_reservoir.h            - Mock reservoir implementation
├── mock_tsdate.h              - Mock time series date class
├── test_common.h              - Shared test utilities and constants
└── CMakeLists.txt             - Build configuration
```

## Test Categories

### 1. SetRbfRelease Tests

Tests basic RBF-based release operations:

- **InitializationTest**: Verifies proper initialization of RBF release objects
- **BasicRbfReleaseTest**: Tests basic RBF release calculation at a center point
- **RbfCenterPointsTest**: Validates RBF behavior at defined center points
- **ReleaseConstraintsTest**: Tests minimum/maximum release constraints
- **RbfInterpolationTest**: Tests interpolation between RBF centers
- **TimeSeriesTest**: Tests RBF releases over a time series
- **ParameterUpdateTest**: Tests dynamic updates to RBF parameters
- **BoundaryConditionsTest**: Tests behavior at extreme pool levels

### 2. SetFiroRbfRelease Tests

Tests FIRO-enhanced functionality:

- **InitializationTest**: Verifies FIRO RBF initialization
- **BasicOperationTest**: Tests basic operation with neutral forecast
- **ForecastInfluenceTest**: Tests impact of different forecast values
- **ForecastFactorTest**: Tests forecast influence factor adjustments 
- **TimeVaryingForecastTest**: Tests operation with changing forecasts
- **ExtremeForecastTest**: Tests behavior with extreme forecast values
- **CombinedEffectsTest**: Tests interaction of pool levels and forecasts

## Test Components

### Mock Classes

1. **MockReservoir**
   - Simulates reservoir behavior for testing
   - Provides customizable elevation-storage relationships
   - Tracks pool elevation, storage, and releases

2. **TSDate**
   - Mocks time series date functionality
   - Provides date arithmetic for testing time-based operations

### Common Test Utilities

Located in `test_common.h`:

- Standard test tolerances
- Default test parameters
- Common test scenarios
- Helper functions for test validation

## Running the Tests

1. Build the tests:
```bash
cd resj
mkdir build && cd build 
cmake ..
make
```

2. Run all tests:
```bash
./reservoir_basic_tests
```

3. Run specific test categories:
```bash
./reservoir_basic_tests --gtest_filter=SetRbfReleaseTest.*
./reservoir_basic_tests --gtest_filter=SetFiroRbfReleaseTest.*
```

## Test Parameters

Default test parameters are defined in `test_common.h`:

- **TEST_TOLERANCE**: 1e-6 (for floating point comparisons)
- **Pool Elevation Range**: 25.0 to 60.0 meters
- **Storage Range**: 100,000 to 3,000,000 cubic meters
- **Release Range**: 0 to 500 cubic meters per second

## Adding New Tests

1. Create new test cases by subclassing from `::testing::Test`
2. Use the provided mock classes for reservoir simulation
3. Follow the existing test patterns for consistency
4. Add test documentation in this README

## Test Coverage

The test suite covers:

1. **Functional Requirements**
   - Basic release calculations
   - RBF interpolation
   - FIRO forecast integration
   - Parameter updates
   - Time series handling

2. **Boundary Conditions**
   - Minimum/maximum pool levels
   - Release constraints
   - Extreme forecasts
   - Edge cases

3. **Error Conditions**
   - Invalid parameters
   - Out-of-range values
   - Resource constraints

## Dependencies

- Google Test (gtest) framework
- C++17 compatible compiler
- CMake 3.10 or higher

## Notes

- Tests use simulated data that approximates real reservoir operations
- Mock classes simplify testing by removing external dependencies
- Test parameters can be adjusted in test_common.h for different scenarios
- Additional test scenarios can be added as needed