#include <gtest/gtest.h>
#include "mocks/resj_main.h"
#include <vector>
#include <fstream>
#include <string>

// Include the source file after mock headers
#include "../../src/model_helpers/executeEvaluation.cxx"

namespace {
    const std::string TEST_OUTPUT_FILE = "test_performance_metrics.txt";
    
    // Mock function to override the real one
    std::string getPerformanceMetricFileName() {
        return TEST_OUTPUT_FILE;
    }
}

class ExecuteEvaluationTest : public ::testing::Test {
protected:
    void SetUp() override {
        testData = {1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f};
        simData = {1.1f, 2.1f, 3.1f, 4.1f, 5.1f, 6.1f};
    }

    void TearDown() override {
        // Clean up test output file
        std::remove(TEST_OUTPUT_FILE.c_str());
    }

    std::string readOutputFile() {
        std::ifstream file(TEST_OUTPUT_FILE);
        if (!file.is_open()) {
            return "";
        }
        std::string content((std::istreambuf_iterator<char>(file)),
                           std::istreambuf_iterator<char>());
        return content;
    }

    std::vector<float> testData;
    std::vector<float> simData;
};

TEST_F(ExecuteEvaluationTest, TestGetStepFromInterval) {
    EXPECT_EQ(getStepFromInterval("hourly"), 1);
    EXPECT_EQ(getStepFromInterval("daily"), 24);
    EXPECT_EQ(getStepFromInterval("monthly"), 720);
    EXPECT_EQ(getStepFromInterval("invalid"), 1);
}

TEST_F(ExecuteEvaluationTest, TestAggregateTimeSeries) {
    std::vector<float> result = aggregateTimeSeries(testData, 2);
    ASSERT_EQ(result.size(), 3);
    EXPECT_FLOAT_EQ(result[0], 3.0f);
    EXPECT_FLOAT_EQ(result[1], 7.0f);
    EXPECT_FLOAT_EQ(result[2], 11.0f);
}

TEST_F(ExecuteEvaluationTest, TestCalculatePerformanceOneInput) {
    calculatePerformanceOneInput(testData, "test", "SUM");
    std::string output = readOutputFile();
    EXPECT_TRUE(output.find("testSum:") != std::string::npos);
}

TEST_F(ExecuteEvaluationTest, TestCalculatePerformanceTwoInputs) {
    calculatePerformanceTwoInputs(testData, simData, "obs", "sim", "MAE");
    std::string output = readOutputFile();
    EXPECT_TRUE(output.find("obs_simMean Absolute Error (MAE):") != std::string::npos);
}

TEST_F(ExecuteEvaluationTest, TestEmptyInput) {
    std::vector<float> emptyData;
    calculatePerformanceOneInput(emptyData, "test", "SUM");
    std::string output = readOutputFile();
    EXPECT_TRUE(output.find("testSum:") != std::string::npos);
}

TEST_F(ExecuteEvaluationTest, TestMismatchedInputs) {
    std::vector<float> shortData = {1.0f, 2.0f};
    calculatePerformanceTwoInputs(testData, shortData, "obs", "sim", "MAE");
    std::string output = readOutputFile();
    // Error message should be logged
    EXPECT_FALSE(output.empty());
}

// Test aggregated performance metrics
TEST_F(ExecuteEvaluationTest, TestAggregatedPerformance) {
    calculateAggregatedPerformanceOneInput(testData, "test", "SUM_daily");
    std::string output = readOutputFile();
    EXPECT_TRUE(output.find("testSum:") != std::string::npos);
}