#ifndef TEST_HELPERS_H
#define TEST_HELPERS_H

#include <string>
#include <vector>

// Mock minimal classes/functions needed for testing
class TimeSeries {
public:
    std::vector<float> getValueCopy() const { return values; }
    std::vector<float> values;
};

template<typename T>
T makeRegularTSHelper(const char*, const char*, int, int, float*, int, int) {
    return T();
}

// Function declarations from executeEvaluation.cxx that we need to test
std::string getPerformanceMetricFileName();
int getStepFromInterval(const std::string& interval);
std::vector<float> aggregateTimeSeries(const std::vector<float>& data, const int& step);
void calculatePerformanceOneInput(std::vector<float> const& obs_rel, const std::string& name, const std::string& operation);
void calculatePerformanceTwoInputs(std::vector<float> const& obs_rel, std::vector<float> const& sim_rel, 
                                 const std::string& name1, const std::string& name2, const std::string& operation);

#endif // TEST_HELPERS_H
