/************************
Header file for chanloss
***************************/

#ifndef _CHANLOSS_8
#define _CHANLOSS_8

#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <ctype.h>
#include <math.h>
#include <string.h>

#include "logging.h"
#include "utilities.h"
#include "timeseries.h"
#include "states.h"
#include "fortranincludes.h"

int outputCount;

int getPotEvapDataFlag(float *pArray);
void readStates(float* pArray, float *cArray);
void writeStates(float* pArray, float *cArray);
void getRequiredInputTimeSeries(float *pArray, int peDataFlag, int driverResolution,
                                float **potEvapTsData, float **instDischargeTsData);

#endif
