#include <gtest/gtest.h>
#include "SetRbfRelease.h"
#include "Reservoir.h"
#include "HourTS.h"
#include "TSList.h"

class SetRbfReleaseTest : public ::testing::Test {
protected:
    void SetUp() override {
        owner = new Reservoir();
        method = new SetRbfRelease(owner);
    }

    void TearDown() override {
        delete method;
        delete owner;
    }

    Reservoir* owner;
    SetRbfRelease* method;
};

TEST_F(SetRbfReleaseTest, Constructor) {
    EXPECT_NE(method, nullptr);
    EXPECT_STREQ(method->getType(), "SETRBFREL");
    EXPECT_EQ(method->_group_id, RELEASE_METHOD);
    EXPECT_EQ(method->_hasStates, 1);
    EXPECT_EQ(method->_isCopy, 0);
    EXPECT_EQ(method->_mode, NORMAL);
    EXPECT_EQ(method->_initialVolume, MISSING);
    EXPECT_EQ(method->_Rmin, MISSING);
}

TEST_F(SetRbfReleaseTest, CopyConstructor) {
    // Set some test values
    method->_initialVolume = 100.0;
    method->_Rmin = 50.0;
    
    // Create RBF parameters
    RBFParams params;
    params.R = 10.0;
    params.t0 = 0.5;
    params.tr = 0.1;
    params.l0 = 0.7;
    params.lr = 0.2;
    method->_table.push_back(params);

    // Create copy
    SetRbfRelease* copy = new SetRbfRelease(*method, owner);
    
    EXPECT_EQ(copy->_initialVolume, method->_initialVolume);
    EXPECT_EQ(copy->_Rmin, method->_Rmin);
    EXPECT_EQ(copy->_table.size(), method->_table.size());
    EXPECT_EQ(copy->_table[0].R, method->_table[0].R);
    EXPECT_EQ(copy->_isCopy, 1);

    delete copy;
}

TEST_F(SetRbfReleaseTest, SetInactiveState) {
    method->_Rmin = 100.0;
    method->_initialVolume = 200.0;
    method->_Active = 1;

    method->setInactiveState();

    EXPECT_EQ(method->_Rmin, 0);
    EXPECT_EQ(method->_initialVolume, MISSING);
    EXPECT_EQ(method->_Active, 0);
}

TEST_F(SetRbfReleaseTest, RBFRelease) {
    // Add test RBF parameters
    RBFParams params1;
    params1.R = 100.0;  // Max release
    method->_table.push_back(params1);

    RBFParams params2;
    params2.R = 50.0;
    params2.t0 = 0.5;  // Mid-year
    params2.tr = 0.2;  // Time spread
    params2.l0 = 0.6;  // Target elevation
    params2.lr = 0.1;  // Elevation spread
    method->_table.push_back(params2);

    // Test RBF release calculation
    double elev = 0.6;  // At target elevation
    double month = 0.5; // At peak month
    
    double release = method->RBFRelease(elev, month);
    
    // Release should be close to maximum when conditions match parameters
    EXPECT_GT(release, 0.0);
    EXPECT_LE(release, 100.0);
}

TEST_F(SetRbfReleaseTest, TransferCO) {
    method->_initialVolume = 100.0;
    method->_Rmin = 50.0;

    // Create old and new carryover arrays
    char old_co[256] = {0};
    char new_co[256] = {0};
    strcpy(old_co + 32, "50.0");      // _Rmin
    strcpy(old_co + 48, "100.0");     // _initialVolume

    int result = method->transferCO(nullptr, old_co, new_co);
    
    EXPECT_EQ(result, 0);
    EXPECT_STREQ(new_co + 32, "50.0");
    EXPECT_STREQ(new_co + 48, "100.0");
}

TEST_F(SetRbfReleaseTest, BuildTable) {
    const char* table_data[] = {
        "100.0 0.5 0.2 0.6 0.1",
        "50.0 0.3 0.15 0.4 0.05"
    };

    int result = method->buildTable(const_cast<char**>(table_data), 2);
    
    EXPECT_EQ(result, STATUS_SUCCESS);
    EXPECT_EQ(method->_table.size(), 2);
    EXPECT_DOUBLE_EQ(method->_table[0].R, 100.0 * method->_tableConv);
    EXPECT_DOUBLE_EQ(method->_table[0].t0, 0.5);
    EXPECT_DOUBLE_EQ(method->_table[0].tr, 0.2);
}

TEST_F(SetRbfReleaseTest, SetCOString) {
    method->_Rmin = 50.0;
    method->_initialVolume = 1000.0;
    
    int result = method->setCOstring();
    EXPECT_EQ(result, STATUS_SUCCESS);
}

TEST_F(SetRbfReleaseTest, FreeDataSpace) {
    int result = method->freeDataSpace();
    EXPECT_EQ(result, STATUS_SUCCESS);
}