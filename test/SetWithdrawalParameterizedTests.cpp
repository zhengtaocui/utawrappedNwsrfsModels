#include <gtest/gtest.h>
#include "SetWithdraw.h"
#include "mock_reservoir.h"
#include "TSDate.h"
#include "test_withdrawal_data.h"

class SetWithdrawalParameterizedTest 
    : public ::testing::TestWithParam<WithdrawalTestScenario> {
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

    SetWithdraw* withdraw;
    MockReservoir* testReservoir;
};

TEST_P(SetWithdrawalParameterizedTest, WithdrawalOperations) {
    const WithdrawalTestScenario& scenario = GetParam();
    
    // Setup initial conditions
    testReservoir->setStorage(scenario.initialStorage);
    testReservoir->setPool(scenario.initialPool);
    
    // Apply withdrawal
    withdraw->setWithdrawal(scenario.proposedWithdrawal);
    
    // Verify results
    EXPECT_DOUBLE_EQ(testReservoir->getWithdrawal(), scenario.expectedWithdrawal)
        << scenario.description;
}

INSTANTIATE_TEST_CASE_P(
    WithdrawalScenarios,
    SetWithdrawalParameterizedTest,
    ::testing::ValuesIn(TEST_SCENARIOS)
);