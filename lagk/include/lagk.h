#ifndef _LAGK_7_
#define _LAGK_7_

#include <ctype.h>
#include <math.h>
#include <malloc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>

#include "fortranCommonIncludes.h"
#include "logging.h"
#include "states.h"
#include "timeseries.h"
#include "utilities.h"

#define MAX_PARRAY 2000
#define MAX_CARRAY 5000
#define BLANK8SPACES "        "

/* Fortran modules */
void initcommonblockspin_(char *fileName);

void pin7_(float *p, float *c);

void ex7_(float *p, float *c, float *qa, float *qb);

void cox7_(float *po, float *co, float *pn, float *cn);

void wksp7_( float *po, float *co, int *wkSize1, int *wkSize2 );

/* C files */
void getRequiredInputTimeSeries( float *parray, float *lagkTsData );

void readStateLagK( float COarray[], float COarray_unused[] );

void writeStateLagK( float COarray[] );

#endif
