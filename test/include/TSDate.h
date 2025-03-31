#ifndef TSDATE_H
#define TSDATE_H

#include <ctime>
#include <string>

class TSDate {
public:
    TSDate(int year, int month, int day, int hour = 0, int minute = 0) 
        : year_(year), month_(month), day_(day), hour_(hour), minute_(minute) {}

    int getYear() const { return year_; }
    int getMonth() const { return month_; }
    int getDay() const { return day_; }
    int getHour() const { return hour_; }
    int getMinute() const { return minute_; }

    TSDate addHours(int hours) const {
        time_t t = toTimeT();
        t += hours * 3600;
        struct tm* tm = localtime(&t);
        return fromTm(*tm);
    }

    struct tm toTm() const {
        struct tm timeinfo = {0};
        timeinfo.tm_year = year_ - 1900;
        timeinfo.tm_mon = month_ - 1;
        timeinfo.tm_mday = day_;
        timeinfo.tm_hour = hour_;
        timeinfo.tm_min = minute_;
        return timeinfo;
    }

    time_t toTimeT() const {
        struct tm tm = toTm();
        return mktime(&tm);
    }

    static TSDate fromTm(const struct tm& tm) {
        return TSDate(tm.tm_year + 1900, tm.tm_mon + 1, 
                     tm.tm_mday, tm.tm_hour, tm.tm_min);
    }

    bool operator==(const TSDate& other) const {
        return year_ == other.year_ && 
               month_ == other.month_ && 
               day_ == other.day_ && 
               hour_ == other.hour_ && 
               minute_ == other.minute_;
    }

    bool operator<(const TSDate& other) const {
        return toTimeT() < other.toTimeT();
    }

private:
    int year_;
    int month_;
    int day_;
    int hour_;
    int minute_;
};

#endif // TSDATE_H