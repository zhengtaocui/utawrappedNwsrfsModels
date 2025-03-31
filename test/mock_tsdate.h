#ifndef MOCK_TSDATE_H
#define MOCK_TSDATE_H

#include <ctime>

class TSDate {
public:
    TSDate(int year, int month, int day, int hour) 
        : year_(year), month_(month), day_(day), hour_(hour) {}

    TSDate addHours(int hours) const {
        time_t t = mktime(&toTm());
        t += hours * 3600;
        
        struct tm* tm = localtime(&t);
        return TSDate(tm->tm_year + 1900, tm->tm_mon + 1, 
                     tm->tm_mday, tm->tm_hour);
    }

    struct tm toTm() const {
        struct tm timeinfo = {0};
        timeinfo.tm_year = year_ - 1900;
        timeinfo.tm_mon = month_ - 1;
        timeinfo.tm_mday = day_;
        timeinfo.tm_hour = hour_;
        return timeinfo;
    }

private:
    int year_;
    int month_;
    int day_;
    int hour_;
};

#endif // MOCK_TSDATE_H