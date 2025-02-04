//------------------------------------------------------------------------------
// Evaluation - base class for Evaluation Materics
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	(1)This class basically defines an interface for expressions.
//------------------------------------------------------------------------------
// History:
// 
// 2 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
#ifndef Evaluation_INCLUDED
#define Evaluation_INCLUDED

#include <string>
#include <vector>
#include "ResJ.h"
#include "resj/TSDate.h"
#include "PerformanceMetricParameters.h"

// Do a forward declaration of the Component class here to avoid a
// circular reference to the class.

class Component;

class Evaluation
{
public:
	virtual Evaluation* copy() = 0; // Function to recursively copy
					// an evaluation object .
	virtual ~Evaluation();		// This forces chaining of the 

	virtual std::string toString() = 0;	// Routine used to print out the 
					// evaluations.
        static int addPerformanceMetricParameters(
                   PerformanceMetricParameters const& pmp );			
        static std::vector< PerformanceMetricParameters> 
		           getPerformanceMetricParameters( );			
        static void setPerformanceMetricParameters(
		       std::vector< PerformanceMetricParameters> const&	);			
private:
	virtual void initialize() = 0;

	static std::vector< PerformanceMetricParameters> _performanceMetricParms;
};

#endif
