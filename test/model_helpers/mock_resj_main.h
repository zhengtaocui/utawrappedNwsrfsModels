#ifndef MOCK_RESJ_MAIN_H
#define MOCK_RESJ_MAIN_H

#include <string>
#include <vector>

class TimeSeries {
public:
    std::vector<float> values;
    std::vector<float> getValueCopy() const { return values; }
};

template<typename T>
T makeRegularTSHelper(const char*, const char*, int, int, float*, int, int) {
    return T();
}

std::string getPerformanceMetricFileName() {
    return "test_output.txt";
}

#endif // MOCK_RESJ_MAIN_H
