//------------------------------------------------------------------------------
// Evaluation.cxx - base class for evaluation
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 2 Feb 2025	Zhengtao Cui     University of Texas at Arlington
//					Created initial version.
//------------------------------------------------------------------------------
//
//
//------------------------------------------------------------------------------
#include "Evaluation.h"
#include "resj_main.h"

Evaluation :: Evaluation(){}

std::vector<PerformanceMetricParameters> Evaluation::_performanceMetricParms
                = std::vector<PerformanceMetricParameters>();

int Evaluation::addPerformanceMetricParameters(
                   PerformanceMetricParameters const& pmp )			
{
	_performanceMetricParms.push_back( pmp );
	return( STATUS_SUCCESS );
}

std::vector< PerformanceMetricParameters > 
                  Evaluation::getPerformanceMetricParameters( )			
{
	return _performanceMetricParms;
}

void Evaluation::setPerformanceMetricParameters(
		std::vector< PerformanceMetricParameters > const& pmps )			
{
	_performanceMetricParms = pmps;
}

Evaluation :: ~Evaluation()
{
	// Nothing yet.

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_evaluation/RCS/Evaluation.cxx,v $";
 static char rcs_id2[] = "$Id: Evaluation.cxx,v 1.2 $";}
/*  ===================================================  */

}
