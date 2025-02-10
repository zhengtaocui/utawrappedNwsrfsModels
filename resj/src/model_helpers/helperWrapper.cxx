#include <iostream>
#include <algorithm>
#include <memory>
#include "resj_main.h"
#include "RegularTSHelper.h"
#include "Evaluation.h"
#include "EvaluationFactory.h"
#include "EvaluationFactoryRegistry.h"
#include "ReliabilityFactory.h"
#include "RMSEFactory.h"

void calculatePerformance( std::vector<float> const& obs_rel, 
		           std::vector<float> const& sim_rel )
{
     for ( int i = 0; i < obs_rel.size(); ++i )
     {
           std::cerr << obs_rel[i] - sim_rel[i] << std::endl;
     }

}

void performanceWrapper( char* obs_id, char* sim_id, 
		char* type, int timestep, int totalNumOfTimeSteps,
	       	float* DataArray, int obs_offset, int sim_offset,
		int obs_isOutput, int sim_isOutput )
{



        auto obs_ts = makeRegularTSHelper< TimeSeries > (
			obs_id, type, timestep,
		       	totalNumOfTimeSteps, DataArray, 
			obs_offset, obs_isOutput );

        auto sim_ts = makeRegularTSHelper< TimeSeries > (
			sim_id, type, timestep,
		       	totalNumOfTimeSteps, DataArray, 
			sim_offset, sim_isOutput );

        calculatePerformance( obs_ts.getValueCopy(),
		              sim_ts.getValueCopy() );

}

void helperWrapper( char* id, char* type, int timestep, int totalNumOfTimeSteps, float* DataArray, int offset, int isOutput )
{
    
        std::cerr << "id = " << id << std::endl;	
        std::cerr << "type = " << type << std::endl;	
	std::cerr << "timestep = " << timestep << std::endl;
	std::cerr << "total timesteps = " << totalNumOfTimeSteps << std::endl;

        RegularTSHelper< TimeSeries > helper = 
		makeRegularTSHelper< TimeSeries > (id, type, timestep,
		       	totalNumOfTimeSteps, DataArray, offset, isOutput );
	std::cerr << helper << std::endl;
	std::cerr << "TSID: " << helper.getTSID() << std::endl;
	std::cerr << "Min: " << helper.min() << std::endl;
	auto start_time = helper.getFirstValueTime();
        std::time_t t = std::chrono::system_clock::to_time_t(start_time);
	std::cerr << std::ctime( &t ) << std::endl; 

}

void evaluationWrapper( int numTimeSeries, char** dataID, char** dataType,
		        int* timeStep, int* desiredTimeStep,
			float* Darray, int* Dindex, int* tsInOut )
{
        auto metrics = Evaluation::getPerformanceMetricParameters( );			
        for_each( metrics.begin(), metrics.end(),
		       []( PerformanceMetricParameters pmp ){
		       std::cerr << "name = " << pmp.name << std::endl;      
		       std::cerr << "type = " << pmp.type << std::endl;      
		       for_each( pmp.tsInputs.begin(),
			       pmp.tsInputs.end(),
			       []( std::pair<std::string,
				      std::string > ts ){
			         std::cerr << " " << ts.first << std::endl;
			         std::cerr << " " << ts.second << std::endl;
			       });
		       } );

       PerformanceMetricParameters metric = metrics[0];

       // Find the indices for the observed and simulated time series
       int observedIndex = -1;
       int simulatedIndex = -1;
       for (int i = 0; i < numTimeSeries; i++)
       {
          for (const auto &tsInput : metric.tsInputs)
          {
             std::cerr << "dataID[" << i << "]=" << dataID[i] << " tsInput.second = " << tsInput.second << std::endl;
             if (strcmp(dataID[i], tsInput.second.c_str()) == 0)
             {
                if (tsInput.first == "RQOT")
                {
                   observedIndex = i;
                }
                else if (tsInput.first == "SQIN")
                {
                   simulatedIndex = i;
                }
             }
          }
       }

       if (observedIndex != -1 && simulatedIndex != -1)
       {
          performanceWrapper(dataID[observedIndex], dataID[simulatedIndex],
                             dataType[observedIndex], timeStep[observedIndex], desiredTimeStep[observedIndex],
                             Darray, Dindex[observedIndex], Dindex[simulatedIndex],
                             tsInOut[observedIndex], tsInOut[simulatedIndex]);
       }
       else
       {
          fprintf(stderr, "Error: Unable to find time series indices for performance metric\n");
       }

       char *performanceMetricFileName = (char *)calloc( FILE_NAME_LENGTH, 
	                                         sizeof(char) );
       strncpy( performanceMetricFileName, getPerformanceMetricFileName(),
	     strlen(getPerformanceMetricFileName()) );
       std::cerr << "performanceMetricFileName = " << std::string( performanceMetricFileName ) << std::endl;

       if ( performanceMetricFileName != NULL )
       {
          free( performanceMetricFileName );
       }
}


void evalfactoryWrapper()
{
     //create the factory registry
     EvaluationFactoryRegistry& registry = EvaluationFactoryRegistry::getInstance();
     //add the reliability factory to the registry
     registry.registerFactory( MetricType::Reliability, 
		                  std::make_unique<ReliabilityFactory>() );

     //add the RMSE factory to the registry
     registry.registerFactory( MetricType::RMSE, 
		                  std::make_unique<RMSEFactory>() );

     //retrieve the reliability factory from the registry
     MetricType reliab_type = MetricType::Reliability; 
     std::unique_ptr<EvaluationFactory> reliab_factory = 
	                            registry.getFactory( reliab_type );

     //retrieve the RMSE factory from the registry
     MetricType rmse_type = MetricType::RMSE; 
     std::unique_ptr<EvaluationFactory> rmse_factory = 
	                            registry.getFactory( rmse_type );

     //makes the reliability object
     std::unique_ptr<Evaluation> reliab_metric = 
	                             reliab_factory->createEvaluation();
     std::cerr << "Metric: " <<reliab_metric->toString() << std::endl;

     //makes the RMSE object
     std::unique_ptr<Evaluation> rmse_metric = 
	                             rmse_factory->createEvaluation();
     std::cerr << "Metric: " << rmse_metric->toString() << std::endl;
}
