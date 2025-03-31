//------------------------------------------------------------------------------
// TSUtil - class for static time series functions
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	(1)	This class contains static functions used to manipulate
//			time series.  Putting functions here rather than in
//			TS, for example, makes it easier to do development
//			because changes to TSUtil do not require a recompile of
//			the derived classes (the way that a recompile of TS
//			would).
//------------------------------------------------------------------------------
// History:
// 
// 05 Jan 1998	Steven A. Malers,	Created initial version of class.
//		Riverside Technology,	Move "static" functions out of TS to
//		inc			here to simplify development.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------

#ifndef TSUtil_INCLUDED
#define TSUtil_INCLUDED

#include <string.h>
#include <stdio.h>
#include "ResJ.h"
#include "resj/TS.h"
#include "resj/TSDate.h"
#include "HourTS.h"

class TSUtil
{
public:
    static const int MAX_POR;    // Get the maximum period.
    static const int MIN_POR;    // Get the minimum period.

    static TS changeInterval(TS *, int, int, unsigned int);
    static HourTS changeIntervalToHour(TS *, unsigned int);
    static char * findTSFile(char *, char *);
    static TSLimits getDataLimits(TS *, TSDate&, TSDate&);
    static TSLimits getPeriodFromTS(int, TS *[], int);
    static TSLimits getValidPeriod(TS *, TSDate, TSDate);
    static TSDate getTSDateFromString(char*);
	static TSDate getTSDateFromShortString(char*);
};

#endif // TSUtil_INCLUDED
