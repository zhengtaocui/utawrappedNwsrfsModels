#ifndef MOCK_RESERVOIR_H
#define MOCK_RESERVOIR_H

#include <vector>
#include "test_common.h"
#include "Reservoir.h"

class MockReservoir : public Reservoir {
private:
    double _pool;
    double _storage;
    double _min_pool;
    double _release;
    double _withdraw;
    std::vector<std::pair<double, double>> _elev_stor_tbl;

public:
    MockReservoir() {
        _pool = DEFAULT_POOL_ELEVATION;
        _storage = DEFAULT_STORAGE;
        _min_pool = MIN_TEST_POOL;
        _release = 0.0;
        _withdraw = 0.0;
        setupDefaultElevationStorageTable();
    }

    virtual ~MockReservoir() {}

    // Required virtual function implementations
    void initialize() override {
        setupDefaultElevationStorageTable();
    }

    double getPool() const override { return _pool; }
    double getStorage() const override { return _storage; }
    double getRelease() const override { return _release; }
    double getWithdrawal() const override { return _withdraw; }
    double getMinPool() const override { return _min_pool; }
    
    void setPool(double value) override { _pool = value; }
    void setStorage(double value) override { _storage = value; }
    void setRelease(double value) override { _release = value; }
    void setWithdrawal(double value) override { _withdraw = value; }

    void setupDefaultElevationStorageTable() {
        _elev_stor_tbl = {
            {20.0, 100000.0},
            {30.0, 500000.0},
            {40.0, 1000000.0},
            {50.0, 2000000.0},
            {60.0, 3000000.0}
        };
    }

    double lookupElevationFromStorage(double storage) const override {
        for (size_t i = 0; i < _elev_stor_tbl.size() - 1; i++) {
            if (storage >= _elev_stor_tbl[i].second && storage <= _elev_stor_tbl[i + 1].second) {
                double ratio = (storage - _elev_stor_tbl[i].second) / 
                             (_elev_stor_tbl[i + 1].second - _elev_stor_tbl[i].second);
                return _elev_stor_tbl[i].first + ratio * 
                       (_elev_stor_tbl[i + 1].first - _elev_stor_tbl[i].first);
            }
        }
        return _elev_stor_tbl[0].first;
    }

    double lookupStorageFromElevation(double elevation) const override {
        for (size_t i = 0; i < _elev_stor_tbl.size() - 1; i++) {
            if (elevation >= _elev_stor_tbl[i].first && elevation <= _elev_stor_tbl[i + 1].first) {
                double ratio = (elevation - _elev_stor_tbl[i].first) / 
                             (_elev_stor_tbl[i + 1].first - _elev_stor_tbl[i].first);
                return _elev_stor_tbl[i].second + ratio * 
                       (_elev_stor_tbl[i + 1].second - _elev_stor_tbl[i].second);
            }
        }
        return _elev_stor_tbl[0].second;
    }
};

#endif // MOCK_RESERVOIR_H