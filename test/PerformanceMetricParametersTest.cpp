#include <gtest/gtest.h>
#include "../src/model_evaluation/PerformanceMetricParameters.h"
#include "../src/model_evaluation/Evaluation.h"
#include <string>
#include <vector>

class PerformanceMetricParametersTest : public ::testing::Test {
protected:
    void SetUp() override {
        // Clear any existing parameters before each test
        std::vector<PerformanceMetricParameters> empty;
        Evaluation::setPerformanceMetricParameters(empty);
    }
};

TEST_F(PerformanceMetricParametersTest, ParsesValidConfiguration) {
    char* first_line[] = {"Metric", "RMSE", "FlowMetric"};
    char* content[] = {"Simulated Flow1", "Observed Flow2"};
    
    int result = parsePerformanceMetricParameters(first_line, 3, content, 2);
    EXPECT_EQ(result, STATUS_SUCCESS);
    
    auto params = Evaluation::getPerformanceMetricParameters();
    ASSERT_EQ(params.size(), 1);
    EXPECT_EQ(params[0].name, "RMSE");
    EXPECT_EQ(params[0].type, "FlowMetric");
    ASSERT_EQ(params[0].tsInputs.size(), 2);
}

TEST_F(PerformanceMetricParametersTest, HandlesEmptyContent) {
    char* first_line[] = {"Metric", "RMSE", "FlowMetric"};
    char* content[] = {};
    
    int result = parsePerformanceMetricParameters(first_line, 3, content, 0);
    EXPECT_EQ(result, STATUS_SUCCESS);
    
    auto params = Evaluation::getPerformanceMetricParameters();
    ASSERT_EQ(params.size(), 1);
    EXPECT_EQ(params[0].tsInputs.size(), 0);
}

TEST_F(PerformanceMetricParametersTest, PreventsDuplicateMetrics) {
    char* first_line[] = {"Metric", "RMSE", "FlowMetric"};
    char* content[] = {"Simulated Flow1", "Observed Flow2"};
    
    // Add first time
    int result1 = parsePerformanceMetricParameters(first_line, 3, content, 2);
    EXPECT_EQ(result1, STATUS_SUCCESS);
    
    // Add same metric again
    int result2 = parsePerformanceMetricParameters(first_line, 3, content, 2);
    EXPECT_EQ(result2, STATUS_SUCCESS);
    
    // Should still only have one instance
    auto params = Evaluation::getPerformanceMetricParameters();
    ASSERT_EQ(params.size(), 1);
}

TEST_F(PerformanceMetricParametersTest, HandlesMultipleMetrics) {
    char* rmse_line[] = {"Metric", "RMSE", "FlowMetric"};
    char* rmse_content[] = {"Simulated Flow1", "Observed Flow2"};
    
    char* reliability_line[] = {"Metric", "Reliability", "DeficitMetric"};
    char* reliability_content[] = {"Deficit Value1"};
    
    int result1 = parsePerformanceMetricParameters(rmse_line, 3, rmse_content, 2);
    int result2 = parsePerformanceMetricParameters(reliability_line, 3, reliability_content, 1);
    
    EXPECT_EQ(result1, STATUS_SUCCESS);
    EXPECT_EQ(result2, STATUS_SUCCESS);
    
    auto params = Evaluation::getPerformanceMetricParameters();
    ASSERT_EQ(params.size(), 2);
    
    // Verify first metric (RMSE)
    EXPECT_EQ(params[0].name, "RMSE");
    EXPECT_EQ(params[0].type, "FlowMetric");
    ASSERT_EQ(params[0].tsInputs.size(), 2);
    
    // Verify second metric (Reliability)
    EXPECT_EQ(params[1].name, "Reliability");
    EXPECT_EQ(params[1].type, "DeficitMetric");
    ASSERT_EQ(params[1].tsInputs.size(), 1);
}