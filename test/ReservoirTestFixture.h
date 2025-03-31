#ifndef RESERVOIR_TEST_FIXTURE_H
#define RESERVOIR_TEST_FIXTURE_H

#include <gtest/gtest.h>
#include "mock_reservoir.h"
#include "test_common.h"

// Standard test scenarios that can be used across different test files
struct ReservoirScenario {
    double initialStorage;
    double initialPool;
    double inflow;
    struct {
        double target;
        bool shouldSucceed;
    } elevation;
    struct {
        double target;
        bool shouldSucceed;
    } release;
    struct {
        double target;
        bool shouldSucceed;
    } withdrawal;
    const char* description;
};

// Common test scenarios
const std::vector<ReservoirScenario> STANDARD_TEST_SCENARIOS = {
    // Normal operation scenario
    {
        1000000.0,  // initialStorage
        50.0,       // initialPool
        10.0,       // inflow
        {45.0, true},    // elevation target
        {100.0, true},   // release target
        {50.0, true},    // withdrawal target
        "Normal operation with sufficient storage"
    },
    
    // Low storage scenario
    {
        200000.0,   // initialStorage
        30.0,       // initialPool
        5.0,        // inflow
        {40.0, false},   // elevation target
        {50.0, false},   // release target
        {25.0, false},   // withdrawal target
        "Low storage limiting all operations"
    },
    
    // High inflow scenario
    {
        800000.0,   // initialStorage
        45.0,       // initialPool
        200.0,      // inflow
        {50.0, true},    // elevation target
        {150.0, true},   // release target
        {75.0, true},    // withdrawal target
        "High inflow allowing all operations"
    },
    
    // Minimum pool protection scenario
    {
        100000.0,   // initialStorage
        25.0,       // initialPool
        2.0,        // inflow
        {20.0, false},   // elevation target below min pool
        {25.0, false},   // limited release
        {10.0, false},   // limited withdrawal
        "Minimum pool protection scenario"
    }
};

// Base test fixture that can be inherited by all reservoir operation tests
class ReservoirOperationsTest : public ::testing::Test {
protected:
    void SetUp() override {
        reservoir = new MockReservoir();
        reservoir->initialize();
    }

    void TearDown() override {
        delete reservoir;
    }

    // Helper methods that can be used by derived test classes
    void setupScenario(const ReservoirScenario& scenario) {
        reservoir->setStorage(scenario.initialStorage);
        reservoir->setPool(scenario.initialPool);
    }

    void verifyMassBalance(double initialStorage, double duration = TimeStepSec) {
        double releaseVolume = reservoir->getRelease() * duration;
        double withdrawalVolume = reservoir->getWithdrawal() * duration;
        double expectedStorage = initialStorage - releaseVolume - withdrawalVolume;
        EXPECT_NEAR(reservoir->getStorage(), expectedStorage, TEST_TOLERANCE);
    }

    void verifyMinPoolProtection() {
        EXPECT_GE(reservoir->getPool(), reservoir->getMinPool());
    }

    MockReservoir* reservoir;
    static constexpr double TimeStepSec = 21600.0; // 6 hours
    static constexpr double TEST_TOLERANCE = 1e-6;
};

#endif // RESERVOIR_TEST_FIXTURE_H