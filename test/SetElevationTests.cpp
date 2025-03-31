#include <gtest/gtest.h>
#include "mock_reservoir.h"
#include "test_common.h"

class SetElevationTest : public ::testing::Test {
protected:
    void SetUp() override {
        reservoir = new MockReservoir();
        reservoir->initialize();
    }

    void TearDown() override {
        delete reservoir;
    }

    // Helper to simulate elevation change
    void simulateElevationChange(double targetElevation, double initialStorage) {
        reservoir->setStorage(initialStorage);
        double currentPool = reservoir->getPool();
        
        // Calculate required storage change
        double targetStorage = reservoir->lookupStorageFromElevation(targetElevation);
        double storageChange = targetStorage - initialStorage;
        
        // Apply change with constraints
        if (targetElevation >= reservoir->getMinPool()) {
            reservoir->setPool(targetElevation);
            reservoir->setStorage(targetStorage);
        }
    }

    MockReservoir* reservoir;
    static constexpr double TimeStepSec = 21600.0; // 6 hours
};

// Test basic elevation setting
TEST_F(SetElevationTest, BasicElevationTest) {
    double testElevation = 45.0;
    double initialStorage = 500000.0;
    
    simulateElevationChange(testElevation, initialStorage);
    EXPECT_DOUBLE_EQ(reservoir->getPool(), testElevation);
}

// Test minimum pool constraint
TEST_F(SetElevationTest, MinPoolConstraintTest) {
    double belowMinElevation = MIN_TEST_POOL - 5.0;
    double initialStorage = 100000.0;
    
    simulateElevationChange(belowMinElevation, initialStorage);
    EXPECT_GE(reservoir->getPool(), MIN_TEST_POOL);
}

// Test elevation-storage relationship
TEST_F(SetElevationTest, ElevationStorageRelationshipTest) {
    std::vector<std::pair<double, double>> testPoints = {
        {30.0, 200000.0},
        {40.0, 400000.0},
        {50.0, 600000.0}
    };
    
    for (const auto& point : testPoints) {
        simulateElevationChange(point.first, point.second);
        double expectedStorage = reservoir->lookupStorageFromElevation(point.first);
        EXPECT_NEAR(reservoir->getStorage(), expectedStorage, TEST_TOLERANCE);
    }
}

// Test rapid elevation changes
TEST_F(SetElevationTest, RapidElevationChangeTest) {
    std::vector<double> elevationSequence = {35.0, 45.0, 40.0, 50.0};
    double initialStorage = 300000.0;
    
    for (double elevation : elevationSequence) {
        simulateElevationChange(elevation, initialStorage);
        EXPECT_GE(reservoir->getPool(), MIN_TEST_POOL);
        initialStorage = reservoir->getStorage();
    }
}

// Test boundary conditions
TEST_F(SetElevationTest, BoundaryConditionsTest) {
    // Test maximum elevation
    double maxElevation = 100.0;
    double largeStorage = 2000000.0;
    simulateElevationChange(maxElevation, largeStorage);
    EXPECT_LE(reservoir->getPool(), maxElevation);
    
    // Test minimum elevation
    double minElevation = MIN_TEST_POOL;
    double smallStorage = 50000.0;
    simulateElevationChange(minElevation, smallStorage);
    EXPECT_GE(reservoir->getPool(), minElevation);
}

// Test invalid inputs
TEST_F(SetElevationTest, InvalidInputTest) {
    // Test negative elevation
    double negativeElevation = -10.0;
    double initialStorage = 100000.0;
    simulateElevationChange(negativeElevation, initialStorage);
    EXPECT_GE(reservoir->getPool(), MIN_TEST_POOL);
    
    // Test extremely high elevation
    double extremeElevation = 1000.0;
    simulateElevationChange(extremeElevation, initialStorage);
    EXPECT_LT(reservoir->getPool(), extremeElevation);
}