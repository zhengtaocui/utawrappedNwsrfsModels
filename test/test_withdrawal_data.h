#ifndef TEST_WITHDRAWAL_DATA_H
#define TEST_WITHDRAWAL_DATA_H

struct WithdrawalTestScenario {
    double initialStorage;
    double initialPool;
    double proposedWithdrawal;
    double expectedWithdrawal;
    const char* description;
};

// Test scenarios representing different operational conditions
static const WithdrawalTestScenario TEST_SCENARIOS[] = {
    // Normal operation scenarios
    {1000000.0, 50.0, 100.0, 100.0, "Normal withdrawal within limits"},
    {500000.0, 45.0, 50.0, 50.0, "Moderate withdrawal"},
    
    // Boundary conditions
    {100000.0, 30.0, 200.0, 150.0, "Limited by available storage"},
    {50000.0, 25.0, 100.0, 75.0, "Near minimum pool elevation"},
    
    // Edge cases
    {10000.0, 20.0, 50.0, 25.0, "Very low storage condition"},
    {2000000.0, 60.0, 300.0, 250.0, "High storage, limited by max withdrawal"},
    
    // Error conditions
    {0.0, 15.0, 25.0, 0.0, "Zero storage condition"},
    {1000000.0, 50.0, -50.0, 0.0, "Negative withdrawal attempt"}
};

// Time series test data
struct TimeSeriesTestPoint {
    int year;
    int month;
    int day;
    int hour;
    double withdrawal;
    double expectedStorage;
};

static const TimeSeriesTestPoint TIME_SERIES_DATA[] = {
    {2024, 1, 1, 0, 100.0, 990000.0},
    {2024, 1, 1, 6, 150.0, 975000.0},
    {2024, 1, 1, 12, 200.0, 955000.0},
    {2024, 1, 1, 18, 175.0, 938000.0},
    {2024, 1, 2, 0, 125.0, 925000.0}
};

#endif // TEST_WITHDRAWAL_DATA_H