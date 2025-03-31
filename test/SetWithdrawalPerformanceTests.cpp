#include <gtest/gtest.h>
#include <chrono>
#include <vector>
#include <random>
#include "SetWithdraw.h"
#include "mock_reservoir.h"
#include "TSDate.h"

class SetWithdrawalPerformanceTest : public ::testing::Test {
protected:
    void SetUp() override {
        testReservoir = new MockReservoir();
        testReservoir->initialize();
        withdraw = new SetWithdraw(testReservoir);
        withdraw->initialize();
    }

    void TearDown() override {
        delete withdraw;
        delete testReservoir;
    }

    // Helper method to generate random withdrawal values
    std::vector<double> generateRandomWithdrawals(int count, 
                                                double min = 0.0, 
                                                double max = 1000.0) {
        std::vector<double> withdrawals;
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<> dis(min, max);
        
        for (int i = 0; i < count; ++i) {
            withdrawals.push_back(dis(gen));
        }
        return withdrawals;
    }

    // Helper to measure execution time
    template<typename Func>
    double measureExecutionTime(Func&& func) {
        auto start = std::chrono::high_resolution_clock::now();
        func();
        auto end = std::chrono::high_resolution_clock::now();
        
        std::chrono::duration<double, std::milli> duration = end - start;
        return duration.count();
    }

    SetWithdraw* withdraw;
    MockReservoir* testReservoir;
};

TEST_F(SetWithdrawalPerformanceTest, BulkWithdrawalOperations) {
    const int NUM_OPERATIONS = 10000;
    auto withdrawals = generateRandomWithdrawals(NUM_OPERATIONS);
    
    double executionTime = measureExecutionTime([&]() {
        for (double w : withdrawals) {
            withdraw->setWithdrawal(w);
        }
    });
    
    // Performance assertion - should complete within reasonable time
    EXPECT_LT(executionTime, 1000.0) << "Bulk withdrawal operations took too long";
}

TEST_F(SetWithdrawalPerformanceTest, TimeSeriesWithdrawalPerformance) {
    const int NUM_DAYS = 365;
    auto withdrawals = generateRandomWithdrawals(NUM_DAYS);
    TSDate startDate(2024, 1, 1, 0);
    
    double executionTime = measureExecutionTime([&]() {
        for (int i = 0; i < NUM_DAYS; ++i) {
            TSDate currentDate = startDate.addHours(i * 24);
            withdraw->setWithdrawalTimeSeries(withdrawals[i], currentDate);
            withdraw->solve(currentDate);
        }
    });
    
    EXPECT_LT(executionTime, 1000.0) << "Time series operations took too long";
}