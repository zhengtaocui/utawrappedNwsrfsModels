//------------------------------------------------------------------------------

//------------------------------------------------------------------------------

//------------------------------------------------------------------------------
#include "PerformanceMetric.h"
#include "ResJSys.h"
#include "resj_main.h"
#include "Component.h"

PerformanceMetric ::PerformanceMetric()
{
    initialize();
}

PerformanceMetric ::PerformanceMetric(const PerformanceMetric &perf)
{
    char routine[] = "PerformanceMetric :: PerformanceMetric";

    initialize();

    // copy the char*s
    strcpy(_id, perf._id);

    // integers
    _is_constructed = perf._is_constructed;
    _t_int = perf._t_int;
    _t_mult = perf._t_mult;
    _mode = perf._mode;
    _Active = perf._Active;
    _group_id = perf._group_id;

    // doubles
    _t_step_in_sec = perf._t_step_in_sec;
    _myValue = perf._myValue;

    // TSDates
    _forecast_date1 = perf._forecast_date1;
    _forecast_date2 = perf._forecast_date2;

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/PerformanceMetric_Constructors.cxx,v $";
        static char rcs_id2[] = "$Id: PerformanceMetric_Constructors.cxx,v 1.5 2006/10/26 15:27:10 hsu Exp $";
    }
    /*  ===================================================  */
}

int PerformanceMetric :: initialize()
{
	_id[0] = '\0';
	_type[0] = '\0';
	_group_id = 0;
	_is_constructed = 0;

	// Default _Active to 0.  It will be copied or set otherwise, as needed
	_Active = 0;

	_mode = NORMAL;

	_ordered = 0;

	return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/PerformanceMetric_initialize.cxx,v $";
 static char rcs_id2[] = "$Id: PerformanceMetric_initialize.cxx,v 1.5 2006/10/26 15:27:21 hsu Exp $";}
/*  ===================================================  */

}
int PerformanceMetric :: _t_int=0;
int PerformanceMetric :: _t_mult=0;
int PerformanceMetric :: _units=SI;
double PerformanceMetric :: _t_step_in_sec;
TSDate PerformanceMetric :: _forecast_date1;
TSDate PerformanceMetric :: _forecast_date2;



PerformanceMetric ::~PerformanceMetric()
{

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/PerformanceMetric_Destructor.cxx,v $";
        static char rcs_id2[] = "$Id: PerformanceMetric_Destructor.cxx,v 1.2 2006/10/26 15:27:13 hsu Exp $";
    }
    /*  ===================================================  */
}

int PerformanceMetric ::isConstructed()
{
    return (_is_constructed);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/PerformanceMetric_isConstructed.cxx,v $";
        static char rcs_id2[] = "$Id: PerformanceMetric_isConstructed.cxx,v 1.2 2006/10/26 15:27:24 hsu Exp $";
    }
    /*  ===================================================  */
}

//------------------------------------------------------------------------------


TSDate PerformanceMetric ::getForecastDate1()
{
    return (_forecast_date1);
}

TSDate PerformanceMetric ::getForecastDate2()
{
    return (_forecast_date2);
}

int PerformanceMetric ::getGroupID()
{
    return (_group_id);
}

char *PerformanceMetric ::getID()
{
    return (_id);
}

int PerformanceMetric ::getTimeInterval()
{
    return (_t_int);
}

int PerformanceMetric ::getTimeMult()
{
    return (_t_mult);
}

double PerformanceMetric ::getTimeStepSec()
{
    return (_t_step_in_sec);
}

char *PerformanceMetric ::getType()
{
    return (_type);
}



void PerformanceMetric ::getMyValueAsOut(double *in, double *out)
{
    // If this is called, instead of the specific PerformanceMetric, do nothing.
}

int PerformanceMetric ::linkCopiedTS(Component *NewOwner, Component *NewRoot)
{
    return (STATUS_SUCCESS);
}

//------------------------------------------------------------------------------
// sendToTS - Default of virutal PerformanceMetric sendToTS( TSDate ).  Does nothing.
//------------------------------------------------------------------------------
// Does nothing as the default of the virtual PerformanceMetric.
//------------------------------------------------------------------------------
// Return:
//     None
// Calls:
//     None
// Errors:
//     None
// Warnings:
//     None
// Debug:
//     None
//------------------------------------------------------------------------------

/**
Does nothing as the default of the virtual PerformanceMetric.
@return none
@param date TSDate required by the PerformanceMetric.
*/
void PerformanceMetric ::sendToTS(TSDate date)
{
    // If this is called, instead of the specific PerformanceMetric, do nothing.
}

//------------------------------------------------------------------------------
// sendToTS - Default of virutal PerformanceMetric sendToTS( TSDate, double ).  Does
//            nothing.
//------------------------------------------------------------------------------
// Does nothing as the default of the virtual PerformanceMetric.
//------------------------------------------------------------------------------
// Return:
//     None
// Calls:
//     None
// Errors:
//     None
// Warnings:
//     None
// Debug:
//     None
//------------------------------------------------------------------------------

/**
Does nothing as the default of the virtual PerformanceMetric.
@return none
@param date TSDate required by the PerformanceMetric.
@param scalar Double required by the PerformanceMetric.
*/
void PerformanceMetric ::sendToTS(TSDate date, double scalar)
{
    // If this is called, instead of the specific PerformanceMetric, do nothing.
}

int PerformanceMetric ::setForecastDate1(TSDate &d)
{
    _forecast_date1 = d;
    return (STATUS_SUCCESS);
}

int PerformanceMetric ::setForecastDate2(TSDate &d)
{
    _forecast_date2 = d;
    return (STATUS_SUCCESS);
}

int PerformanceMetric ::setID(char *id)
{

    char routine[] = "PerformanceMetric :: setID";

    if (!strcmp(id, ""))
    {
        /*AVCP PrintWarning( 1, routine,*/
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                                         "%s (%s) - PerformanceMetric ID is blank.", warnStr, routine);
        return (STATUS_FAILURE);
    }
    else
    {
        strcpy(_id, id);
    }
    return (STATUS_SUCCESS);
}

void PerformanceMetric ::setInactiveState()
{
    char routine[] = "PerformanceMetric::setInactiveState";

    _Active = 0;

    return;
}

int PerformanceMetric ::setCOstring()
{
    char routine[] = "PerformanceMetric::setCOstring";

    return (STATUS_SUCCESS);
}

int PerformanceMetric ::setCOstring(TSDate &cur_date)
{
    char routine[] = "PerformanceMetric::setCOstring";

    return (STATUS_SUCCESS);
}

int PerformanceMetric ::setTimeStep(int mult)
{
    return (setTimeStep(3600, mult));
}

int PerformanceMetric ::setTimeStep(int interval, int mult)
{
    if (interval == 0 || mult == 0)
    {
        return (STATUS_FAILURE);
    }
    _t_int = interval;
    _t_mult = mult;
    _t_step_in_sec = (double)_t_int * (double)_t_mult;
    return (STATUS_SUCCESS);
}

void PerformanceMetric ::setUnitType(int type)
{
    _units = type;
    return;
}
int PerformanceMetric ::getUnitType()
{
    return (_units);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/PerformanceMetric_SetGet.cxx,v $";
        static char rcs_id2[] = "$Id: PerformanceMetric_SetGet.cxx,v 1.5 2006/10/26 15:27:16 hsu Exp $";
    }
    /*  ===================================================  */
}
