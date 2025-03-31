#ifndef TEST_CONFIG_H
#define TEST_CONFIG_H

#include <vector>
#include <utility>

// Test elevation-storage relationship table
// Format: {elevation (m), storage (m³)}
const std::vector<std::pair<double, double>> TEST_ELEV_STOR_TABLE = {
    {20.0, 100000.0},    // Minimum pool
    {25.0, 200000.0},
    {30.0, 400000.0},
    {35.0, 600000.0},
    {40.0, 800000.0},
    {45.0, 1000000.0},
    {50.0, 1200000.0},
    {55.0, 1500000.0},
    {60.0, 2000000.0}    // Maximum pool
};

// Test withdrawal limits at different pool elevations
// Format: {elevation (m), max_withdrawal (m³/s)}
const std::vector<std::pair<double, double>> TEST_WITHDRAWAL_LIMITS = {
    {20.0, 50.0},     // Minimum withdrawal at minimum pool
    {30.0, 100.0},
    {40.0, 200.0},
    {50.0, 300.0},
    {60.0, 400.0}     // Maximum withdrawal at maximum pool
};

// Test time steps for temporal tests (in hours)
const std::vector<int> TEST_TIME_STEPS = {1, 6, 12, 24};

#endif // TEST_CONFIG_H