#ifndef SET_WITHDRAW_H
#define SET_WITHDRAW_H

#include "Reservoir.h"
#include "HourTS.h"
#include "TSDate.h"

class SetWithdraw {
public:
    SetWithdraw(Reservoir* owner) : _owner(owner), _initialVolume(0.0) {}
    
    virtual ~SetWithdraw() {}
    
    void initialize() {
        _initialVolume = _owner->getStorage();
    }
    
    void setWithdrawal(double value) {
        if (value >= 0.0) {
            _owner->setWithdrawal(value);
        }
    }
    
    void setWithdrawalTimeSeries(double value, const TSDate& date) {
        if (_ts == nullptr) {
            _ts = new HourTS();
        }
        _ts->setDataValue(date, value);
    }
    
    int solve(const TSDate& date) {
        if (_ts != nullptr) {
            double value = _ts->getDataValue(date);
            setWithdrawal(value);
        }
        return 0;
    }

private:
    Reservoir* _owner;
    double _initialVolume;
    HourTS* _ts = nullptr;
};

#endif // SET_WITHDRAW_H