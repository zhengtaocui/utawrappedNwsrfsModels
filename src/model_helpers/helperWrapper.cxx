#include <iostream>
#include <algorithm>
#include <memory>
#include <numeric>
#include <cstring>
#include "resj_main.h"
#include "helperWrapper.h"
#include "RegularTSHelper.h"
#include "Evaluation.h"
#include "EvaluationFactory.h"
#include "EvaluationFactoryRegistry.h"
#include "ReliabilityFactory.h"
#include "RMSEFactory.h"

void helperWrapper(char *id, char *type, int timestep, int totalNumOfTimeSteps, float *DataArray, int offset, int isOutput)
{
   std::cerr << "Entering helperWrapper" << std::endl;
   std::cerr << "id = " << id << std::endl;
   std::cerr << "type = " << type << std::endl;
   std::cerr << "timestep = " << timestep << std::endl;
   std::cerr << "total timesteps = " << totalNumOfTimeSteps << std::endl;

   // RegularTSHelper<TimeSeries> helper =
   //     makeRegularTSHelper<TimeSeries>(id, type, timestep,
   //                                     totalNumOfTimeSteps, DataArray, offset, isOutput);
   // std::cerr << helper << std::endl;
   // std::cerr << "TSID: " << helper.getTSID() << std::endl;
   // std::cerr << "Min: " << helper.min() << std::endl;
   // auto start_time = helper.getFirstValueTime();
   // std::time_t t = std::chrono::system_clock::to_time_t(start_time);
   // std::cerr << std::ctime(&t) << std::endl;
   // std::cerr << "Exiting helperWrapper" << std::endl;
}
