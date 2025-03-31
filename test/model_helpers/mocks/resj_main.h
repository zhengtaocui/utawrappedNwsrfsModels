#ifndef MOCK_RESJ_MAIN_H
#define MOCK_RESJ_MAIN_H

#include <string>
#include <vector>

// Mock minimal implementation
std::string getPerformanceMetricFileName() {
    return "test_output.txt";
}

class TimeSeries {
public:
    std::vector<float> values;
    std::vector<float> getValueCopy() const { return values; }
};

template<typename T>
T makeRegularTSHelper(const char*, const char*, int, int, float*, int, int) {
    return T();
}

struct PerformanceMetricParameters {
    std::string name;
    std::string type;
    std::vector<std::pair<std::string, std::string>> tsInputs;
};

namespace Evaluation {
    std::vector<PerformanceMetricParameters> getPerformanceMetricParameters() {
        return std::vector<PerformanceMetricParameters>();
    }
}

#endif // MOCK_RESJ_MAIN_H
