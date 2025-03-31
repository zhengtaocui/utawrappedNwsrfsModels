#ifndef TEST_COMMON_H
#define TEST_COMMON_H

// Common test constants
constexpr double TEST_TOLERANCE = 1e-6;
constexpr double DEFAULT_POOL_ELEVATION = 45.0;
constexpr double DEFAULT_STORAGE = 1000000.0;
constexpr double MIN_TEST_POOL = 25.0;
constexpr double MAX_TEST_POOL = 60.0;
constexpr double MIN_TEST_RELEASE = 0.0;
constexpr double MAX_TEST_RELEASE = 500.0;
constexpr double MIN_TEST_STORAGE = 100000.0;
constexpr double MAX_TEST_STORAGE = 3000000.0;

// Common enums for elevation-storage table operations
enum LookupMode {
    GETCOLUMN_1 = 0,  // Get first column (elevation)
    GETCOLUMN_2 = 1   // Get second column (storage)
};

constexpr bool ALLOW_BOUNDS = true;

// Test scenario data structures
struct TestScenario {
    double initialStorage;
    double initialPool;
    double expectedRelease;
    const char* description;
};

// Helper functions
inline bool isWithinTolerance(double value1, double value2, double tolerance = TEST_TOLERANCE) {
    return std::abs(value1 - value2) <= tolerance;
}

#endif // TEST_COMMON_H