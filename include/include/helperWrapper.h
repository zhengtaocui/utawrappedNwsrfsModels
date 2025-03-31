#ifndef _HELPERWRAPPER_
#define _HELPERWRAPPER_

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <math.h>
#include <ctype.h>
#include <malloc.h>

#if defined(__cplusplus) || defined(c_plusplus)
extern "C" {
#endif /* C++ */

#include "fortranCommonIncludes.h"
#include "logging.h"
#include "timeseries.h"
#include "utilities.h"

extern void helperWrapper( char* id, char* type, int timestep, int totalNumOfTimeSteps, 
		float* DataArray, int offset, int isOutput );

#if defined(__cplusplus) || defined(c_plusplus)
}
#endif /* C++ */

#endif
