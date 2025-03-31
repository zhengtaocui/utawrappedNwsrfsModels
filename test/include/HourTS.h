#ifndef HOUR_TS_H
#define HOUR_TS_H

#include <map>
#include "TSDate.h"

class HourTS {
public:
    HourTS() {}
    virtual ~HourTS() {}

    void setDataValue(const TSDate& date, double value) {
        _data[date] = value;
    }
    
    double getDataValue(const TSDate& date) const {
        auto it = _data.find(date);
        return it != _data.end() ? it->second : 0.0;
    }

    void clearData() {
        _data.clear();
    }

private:
    std::map<TSDate, double> _data;
};

#endif // HOUR_TS_H