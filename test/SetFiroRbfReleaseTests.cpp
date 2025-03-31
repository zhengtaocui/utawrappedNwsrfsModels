#include <gtest/gtest.h>
#include "SetFiroRbfRelease.h"
#include "Reservoir.h"
#include "HourTS.h"
#include "TSList.h"

class SetFiroRbfReleaseTest : public ::testing::Test {
protected:
    void SetUp() override {
        owner = new Reservoir();
        owner->_min_release = 10.0;
        method = new SetFiroRbfRelease(owner);
    }

    void TearDown() override {
        delete method;
        delete owner;
    }

    Reservoir* owner;
    SetFiroRbfRelease* method;
};

TEST_F(SetFiroRbfReleaseTest, Constructor) {
    EXPECT_NE(method, nullptr);
    EXPECT_STREQ(method->getType(), "SETFIRORBFREL");
    EXPECT_EQ(method->_group_id, RELEASE_METHOD);
    EXPECT_EQ(method->_hasStates, 1);
    EXPECT_EQ(method->_isCopy, 0);
    EXPECT_EQ(method->_mode, NORMAL);
    EXPECT_EQ(method->_initialVolume, MISSING);
    EXPECT_EQ(method->_Rmin, MISSING);
}

TEST_F(SetFiroRbfReleaseTest, CopyConstructor) {
    // Set some test values
    method->_initialVolume = 100.0;
    method->_Rmin = 50.0;
    
    // Create RBF parameters
    FiroRBFParams params;
    params.R = 10.0;
    params.t00 = 0.5;
    params.tr0 = 0.1;
    params.l00 = 0.7;
    params.lr0 = 0.2;
    method->_table.push_back(params);

    // Create copy
    SetFiroRbfRelease* copy = new SetFiroRbfRelease(*method, owner);
    
    EXPECT_EQ(copy->_initialVolume, method->_initialVolume);
    EXPECT_EQ(copy->_Rmin, method->_Rmin);
    EXPECT_EQ(copy->_table.size(), method->_table.size());
    EXPECT_EQ(copy->_table[0].R, method->_table[0].R);
    EXPECT_EQ(copy->_isCopy, 1);

    delete copy;
}

TEST_F(SetFiroRbfReleaseTest, SetInactiveState) {
    method->_Rmin = 100.0;
    method->_initialVolume = 200.0;
    method->_Active = 1;

    method->setInactiveState();

    EXPECT_EQ(method->_Rmin, 0);
    EXPECT_EQ(method->_initialVolume, MISSING);
    EXPECT_EQ(method->_Active, 0);
}

TEST_F(SetFiroRbfReleaseTest, RBFRelease) {
    // Add test RBF parameters
    FiroRBFParams params1;
    params1.R = 100.0;  // Max release
    method->_table.push_back(params1);

    FiroRBFParams params2;
    params2.R = 50.0;
    params2.t00 = 0.5;  // Mid-year
    params2.tr0 = 0.2;  // Time spread
    params2.l00 = 0.6;  // Target elevation
    params2.lr0 = 0.1;  // Elevation spread
    method->_table.push_back(params2);

    // Test RBF release calculation
    double elev = 0.6;  // At target elevation
    double month = 0.5; // At peak month
    
    double release = method->RBFRelease(elev, month);
    
    // Release should be close to maximum when conditions match parameters
    EXPECT_GT(release, 0.0);
    EXPECT_LE(release, 100.0);
}

TEST_F(SetFiroRbfReleaseTest, SolveMethod) {
    TSDate cur_date(2024, 6, 15, 0, 0);  // Mid-year
    owner->_prev_date = TSDate(2024, 6, 14, 0, 0);
    owner->_prevPool = 100.0;
    
    // Setup RBF parameters
    FiroRBFParams params1;
    params1.R = 100.0;  // Max release
    method->_table.push_back(params1);

    FiroRBFParams params2;
    params2.R = 50.0;
    params2.t00 = 0.5;  // Mid-year
    params2.tr0 = 0.2;
    params2.l00 = 100.0;
    params2.lr0 = 10.0;
    method->_table.push_back(params2);

    method->solveMethod(cur_date, 0, nullptr);

    // Verify release was set and meets minimum
    EXPECT_GE(owner->_release, owner->_min_release);
}

// Test building RBF table from input parameters
TEST_F(SetFiroRbfReleaseTest, BuildTable) {
    const char* table_data[] = {
        "100.0 0.5 0.2 0.6 0.1",
        "50.0 0.3 0.15 0.4 0.05"
    };

    int result = method->buildTable(const_cast<char**>(table_data), 2);
    
    EXPECT_EQ(result, STATUS_SUCCESS);
    EXPECT_EQ(method->_table.size(), 2);
    EXPECT_DOUBLE_EQ(method->_table[0].R, 100.0 * method->_tableConv);
    EXPECT_DOUBLE_EQ(method->_table[0].t00, 0.5);
    EXPECT_DOUBLE_EQ(method->_table[0].tr0, 0.2);
}

// Test setting carryover string
TEST_F(SetFiroRbfReleaseTest, SetCOString) {
    method->_Rmin = 50.0;
    method->_initialVolume = 1000.0;
    
    int result = method->setCOstring();
    EXPECT_EQ(result, STATUS_SUCCESS);
}