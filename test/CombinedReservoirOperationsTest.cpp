#include <gtest/gtest.h>
#include "mock_reservoir.h"
#include "test_common.h"
#include <queue>

class CombinedReservoirOperationsTest : public ::testing::Test {
protected:
    void SetUp() override {
        reservoir = new MockReservoir();
        reservoir->initialize();
        reservoir->setStorage(DEFAULT_STORAGE);
        reservoir->setPool(DEFAULT_POOL_ELEVATION);
    }

    void TearDown() override {
        delete reservoir;
    }

    // Combined operation simulator
    void simulateCombinedOperations(
        std::optional<double> targetElevation,
        std::optional<double> targetRelease,
        std::optional<double> targetWithdrawal,
        double duration = TimeStepSec
    ) {
        double currentStorage = reservoir->getStorage();
        double currentPool = reservoir->getPool();
        
        // Process operations in priority order:
        // 1. Minimum pool protection
        // 2. Required release
        // 3. Target elevation
        // 4. Withdrawal
        
        // Calculate available water
        double availableWater = currentStorage - 
            reservoir->lookupStorageFromElevation(reservoir->getMinPool());
        
        // Track water allocation
        double waterAllocated = 0.0;
        
        // Process release first (highest priority after min pool)
        if (targetRelease.has_value()) {
            double maxRelease = availableWater / duration;
            double actualRelease = std::min(targetRelease.value(), maxRelease);
            reservoir->setRelease(actualRelease);
            waterAllocated += actualRelease * duration;
        }
        
        // Process elevation target
        if (targetElevation.has_value()) {
            double targetStorage = reservoir->lookupStorageFromElevation(
                std::max(targetElevation.value(), reservoir->getMinPool())
            );
            
            // Check if we have enough water left
            if (currentStorage - waterAllocated >= targetStorage) {
                reservoir->setPool(targetElevation.value());
                reservoir->setStorage(targetStorage);
                waterAllocated = currentStorage - targetStorage;
            }
        }
        
        // Process withdrawal last (lowest priority)
        if (targetWithdrawal.has_value()) {
            double remainingWater = currentStorage - waterAllocated;
            double maxWithdrawal = remainingWater / duration;
            double actualWithdrawal = std::min(targetWithdrawal.value(), maxWithdrawal);
            reservoir->setWithdrawal(actualWithdrawal);
            waterAllocated += actualWithdrawal * duration;
        }
        
        // Update final storage
        double finalStorage = currentStorage - waterAllocated;
        reservoir->setStorage(finalStorage);
        reservoir->setPool(reservoir->lookupElevationFromStorage(finalStorage));
    }

    MockReservoir* reservoir;
    static constexpr double TimeStepSec = 21600.0; // 6 hours
};

// Test priority ordering
TEST_F(CombinedReservoirOperationsTest, OperationPriorityTest) {
    // Set up a scenario where we can't satisfy all operations
    double targetElevation = 45.0;  // Would require significant storage
    double targetRelease = 100.0;   // High priority release
    double targetWithdrawal = 50.0; // Low priority withdrawal
    
    simulateCombinedOperations(
        targetElevation,
        targetRelease,
        targetWithdrawal
    );
    
    // Verify release was prioritized
    EXPECT_NEAR(reservoir->getRelease(), targetRelease, TEST_TOLERANCE);
    
    // Verify minimum pool maintained
    EXPECT_GE(reservoir->getPool(), reservoir->getMinPool());
    
    // Verify withdrawal was reduced if needed
    EXPECT_LE(reservoir->getWithdrawal(), targetWithdrawal);
}

// Test conflicting operations
TEST_F(CombinedReservoirOperationsTest, ConflictingOperationsTest) {
    // Set conflicting targets
    double highElevation = 55.0;    // Requires storing water
    double highRelease = 200.0;     // Requires releasing water
    
    simulateCombinedOperations(
        highElevation,
        highRelease,
        std::nullopt  // No withdrawal
    );
    
    // Release should be honored over elevation target
    EXPECT_LT(reservoir->getPool(), highElevation);
}

// Test sequential operations
TEST_F(CombinedReservoirOperationsTest, SequentialOperationsTest) {
    struct Operation {
        std::optional<double> elevation;
        std::optional<double> release;
        std::optional<double> withdrawal;
    };
    
    std::vector<Operation> sequence = {
        {45.0, 50.0, 25.0},    // Moderate demands
        {40.0, 100.0, 25.0},   // Increased release
        {50.0, 25.0, 25.0},    // Store water
        {45.0, 75.0, 25.0}     // Return to moderate
    };
    
    for (const auto& op : sequence) {
        simulateCombinedOperations(op.elevation, op.release, op.withdrawal);
        EXPECT_GE(reservoir->getPool(), reservoir->getMinPool());
        EXPECT_GE(reservoir->getStorage(), 0.0);
    }
}

// Test mass balance
TEST_F(CombinedReservoirOperationsTest, MassBalanceTest) {
    double initialStorage = reservoir->getStorage();
    
    // Perform multiple operations
    simulateCombinedOperations(45.0, 100.0, 50.0);
    
    // Calculate expected storage change
    double releaseVolume = reservoir->getRelease() * TimeStepSec;
    double withdrawalVolume = reservoir->getWithdrawal() * TimeStepSec;
    double expectedStorage = initialStorage - releaseVolume - withdrawalVolume;
    
    EXPECT_NEAR(reservoir->getStorage(), expectedStorage, TEST_TOLERANCE);
}

// Test extreme scenarios
TEST_F(CombinedReservoirOperationsTest, ExtremeScenarioTest) {
    // Test very low storage scenario
    reservoir->setStorage(100000.0);  // Very low storage
    
    simulateCombinedOperations(
        55.0,   // Try to raise pool significantly
        100.0,  // Try significant release
        50.0    // Try significant withdrawal
    );
    
    // Verify minimum pool protection
    EXPECT_GE(reservoir->getPool(), reservoir->getMinPool());
    EXPECT_GE(reservoir->getStorage(), 0.0);
    
    // Test very high storage scenario
    reservoir->setStorage(2000000.0);  // Very high storage
    
    simulateCombinedOperations(
        35.0,   // Try to lower pool significantly
        200.0,  // Try large release
        100.0   // Try large withdrawal
    );
    
    // Verify operations were possible
    EXPECT_NEAR(reservoir->getRelease(), 200.0, TEST_TOLERANCE);
    EXPECT_NEAR(reservoir->getWithdrawal(), 100.0, TEST_TOLERANCE);
}

// Test timing-dependent scenarios
TEST_F(CombinedReservoirOperationsTest, TimingDependentTest) {
    std::vector<double> timeSteps = {3600.0, 7200.0, 21600.0, 86400.0}; // 1h, 2h, 6h, 24h
    
    for (double timeStep : timeSteps) {
        reservoir->setStorage(DEFAULT_STORAGE);
        
        simulateCombinedOperations(45.0, 100.0, 50.0, timeStep);
        
        // Verify time-dependent constraints
        EXPECT_GE(reservoir->getPool(), reservoir->getMinPool());
        EXPECT_GE(reservoir->getStorage(), 0.0);
    }
}