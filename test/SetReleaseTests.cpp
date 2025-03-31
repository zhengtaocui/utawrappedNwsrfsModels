#include <gtest/gtest.h>
#include "mock_reservoir.h"
#include "test_common.h"

class SetReleaseTest : public ::testing::Test {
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

    // Helper to simulate release operation
    void simulateRelease(double targetRelease, double duration = TimeStepSec) {
        double currentStorage = reservoir->getStorage();
        double maxPossibleRelease = currentStorage / duration;
        
        // Apply release with constraints
        double actualRelease = std::min(targetRelease, maxPossibleRelease);
        if (actualRelease >= 0) {
            reservoir->setRelease(actualRelease);
            double newStorage = currentStorage - (actualRelease * duration);
            reservoir->setStorage(newStorage);
            reservoir->setPool(reservoir->lookupElevationFromStorage(newStorage));
        }
    }

    MockReservoir* reservoir;
    static constexpr double TimeStepSec = 21600.0; // 6 hours
};

// Test basic release setting
TEST_F(SetReleaseTest, BasicReleaseTest) {
    double testRelease = 50.0;
    simulateRelease(testRelease);
    EXPECT_DOUBLE_EQ(reservoir->getRelease(), testRelease);
}

// Test release limited by available storage
TEST_F(SetReleaseTest, StorageLimitedReleaseTest) {
    double initialStorage = 100000.0;
    reservoir->setStorage(initialStorage);
    
    // Try to release more than available
    double largeRelease = initialStorage / TimeStepSec * 2;
    simulateRelease(largeRelease);
    
    // Release should be limited by available storage
    EXPECT_LT(reservoir->getRelease(), largeRelease);
    EXPECT_GE(reservoir->getStorage(), 0.0);
}

// Test release effect on pool elevation
TEST_F(SetReleaseTest, ReleasePoolEffectTest) {
    double initialPool = reservoir->getPool();
    double testRelease = 100.0;
    
    simulateRelease(testRelease);
    
    // Pool elevation should decrease after release
    EXPECT_LT(reservoir->getPool(), initialPool);
}

// Test sequential releases
TEST_F(SetReleaseTest, SequentialReleaseTest) {
    std::vector<double> releaseSequence = {50.0, 75.0, 100.0, 25.0};
    double initialStorage = reservoir->getStorage();
    
    for (double release : releaseSequence) {
        double storageBeforeRelease = reservoir->getStorage();
        simulateRelease(release);
        
        // Verify storage decrease matches release volume
        double expectedStorage = storageBeforeRelease - (release * TimeStepSec);
        EXPECT_NEAR(reservoir->getStorage(), expectedStorage, TEST_TOLERANCE);
    }
}

// Test minimum pool constraint during release
TEST_F(SetReleaseTest, MinPoolConstraintTest) {
    // Set storage near minimum pool level
    double storageNearMin = reservoir->lookupStorageFromElevation(MIN_TEST_POOL + 1.0);
    reservoir->setStorage(storageNearMin);
    
    double testRelease = 50.0;
    simulateRelease(testRelease);
    
    // Verify minimum pool is maintained
    EXPECT_GE(reservoir->getPool(), MIN_TEST_POOL);
}

// Test invalid release values
TEST_F(SetReleaseTest, InvalidReleaseTest) {
    // Test negative release
    simulateRelease(-100.0);
    EXPECT_GE(reservoir->getRelease(), 0.0);
    
    // Test zero release
    simulateRelease(0.0);
    EXPECT_GE(reservoir->getRelease(), 0.0);
    
    // Test extremely large release
    double extremeRelease = 1000000.0;
    simulateRelease(extremeRelease);
    EXPECT_LT(reservoir->getRelease(), extremeRelease);
}

// Test release with varying time steps
TEST_F(SetReleaseTest, TimeStepVariationTest) {
    double testRelease = 100.0;
    std::vector<double> timeSteps = {3600.0, 7200.0, 21600.0, 86400.0}; // 1h, 2h, 6h, 24h
    
    for (double timeStep : timeSteps) {
        double initialStorage = DEFAULT_STORAGE;
        reservoir->setStorage(initialStorage);
        
        simulateRelease(testRelease, timeStep);
        
        double expectedStorage = initialStorage - (testRelease * timeStep);
        EXPECT_NEAR(reservoir->getStorage(), expectedStorage, TEST_TOLERANCE);
    }
}