#include <iostream>
#include "resj_main.h"
#include "RegularTSHelper.h"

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

