
//#include <iostream>
//#include <fstream>
//#include <sstream>
#include <algorithm>
#include "PerformanceMetricParameters.h"
#include "Evaluation.h"
#include "resj_main.h"
#include "logging.h"


// Function to parse performance metrics from a file
int parsePerformanceMetricParameters( char** first_line, 
		                       int const& first_line_ntokens,
		                       char** content, 
		                       int const& content_num_lines  )
{
	char routine[]="(PerformanceMetricParameters :: parsePerformanceMetricParameters) -";
	char** list = NULL;
	int nlist = 0;
	PerformanceMetricParameters currentMetric;

	currentMetric.name = std::string( first_line[1] );
	currentMetric.type = std::string( first_line[2] );

	for ( int i = 0; i < content_num_lines; ++i )
	{
            list = BreakStringList( content[i], " \n\t", 
			DELIM_SKIP_BLANKS, &nlist);
	    if ( list == NULL ||  nlist != 3 )
	    {
		logMessageWithArgsAndExitOnError( FATAL_LEVEL, 
		        "%s %s Expecting 3 parts to Parameter Line \"%s\".", 
		        errorStr, routine, content[i] );
	    }
                      // list[1] is tsType
		      // list[2] is tsName
	    currentMetric.tsInputs.emplace_back( std::string( list[1] ),
				               std::string( list[2] ) );
	}

        std::vector<PerformanceMetricParameters> pmps =
		Evaluation::getPerformanceMetricParameters();

	//check if the parameters already exist
	std::vector<PerformanceMetricParameters>::iterator p =
		std::find_if(pmps.begin(), pmps.end(), 
		      [&currentMetric](const auto &i) {
                   if (i.name == currentMetric.name && 
		       i.type == currentMetric.type )
		   {
                      return true;
		   }
                   return false;
                  });

	//if not found
	if ( p == pmps.end() )
	{
	     Evaluation::addPerformanceMetricParameters(currentMetric);
	}
	return( STATUS_SUCCESS );
}

