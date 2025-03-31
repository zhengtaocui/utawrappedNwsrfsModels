#ifndef TEST_WITHDRAWAL_DATA_H
#define TEST_WITHDRAWAL_DATA_H

#include <vector>
#include <string>

struct WithdrawalTestScenario {
    std::string description;
    double initialStorage;
    double initialPool;
    double proposedWithdrawal;
    double expectedWithdrawal;
};

const std::vector<WithdrawalTestScenario> TEST_SCENARIOS = {
    {
        "Normal withdrawal within limits",
        1000000.0,  // initialStorage
        45.0,       // initialPool
        500.0,      // proposedWithdrawal
        500.0       // expectedWithdrawal
    },
    {
        "Zero withdrawal",
        1000000.0,  // initialStorage
        45.0,       // initialPool
        0.0,        // proposedWithdrawal
        0.0         // expectedWithdrawal
    },
    {
        "Negative withdrawal should be set to zero",
        1000000.0,  // initialStorage
        45.0,       // initialPool
        -100.0,     // proposedWithdrawal
        0.0         // expectedWithdrawal
    }
};

#endif // TEST_WITHDRAWAL_DATA_H