//------------------------------------------------------------------------------
// calcPerformanceMax::construct - Reads a stringlist and constructs release ts. 
//------------------------------------------------------------------------------


//------------------------------------------------------------------------------
#include "resj_main.h"
// #include "calcPerformanceMax.h"
#include "PerformanceMetric.h"
#include "ResJSys.h"
#include "calcPerformanceMax.h"
#include <string.h>
#include "resj_main.h"

#include <cmath>


// #include "ReservoirPerformance.h" 

// Required to use ResJSys::getIPR to call
// ResJ_ccwrite()

int calcPerformanceMax::construct(char **re_list, int n_items)
{
	char routine[]="calcPerformanceMax::construct", **list=NULL, temp[MAXC],
		**sub_list = NULL, ts_id[MAXC] = "";
	int i, j, nlist=0, nsublist = 0, table_found = 0, totErrs = 0, 
		WarnedOnce = 0;
	double ffactor=1,lfactor=1,vfactor=1,tempVal;

	if( PerformanceMetric::getUnitType() == ENGLISH ) {
		ffactor = 0.028317;
		lfactor = 0.3048;
		vfactor = 1233.5;
                _tableConv = 0.028317;
	}

	// If we get here, we have found (and removed) matching CALCINFLOW and 
	//	ENDCALCINFLOW keywords.
	for( i = 0; i < n_items; i++ ) {
		if( list ) {
			list = FreeStringList( list );
		}

		if( strlen( re_list[i] ) == 0 || re_list[i][0] == '#' ){
			continue;
		}
		list = BreakStringList( re_list[i], " \n\t", 
			DELIM_SKIP_BLANKS, &nlist );
		if( nlist == 0 || list == NULL ) {
			/*AVCP PrintError( routine,*/
			 logMessageWithArgsAndExitOnError( FATAL_LEVEL,
			 "%s (%s) - Troubles getting data for %s %s %s.", 
			 errorStr, routine, _type, _owner->getID(), _id );
			/*AVCP totErrs++;
			  continue;*/
		}

		// Check for input time series - the only applicable input for
		//  this PerformanceMetric would be an rbf elevation time series.
		if( !strcasecmp( list[0], "TSINPUT" ) ) {
			if ( nlist < 3 ) {
				/* AVCP totErrs++;
	                        PrintError( routine, */
				logMessageWithArgsAndExitOnError(FATAL_LEVEL,
												 "%s (%s) - Keyword RBFELEVATION "
												 "and timeseries identifier required "
												 "immediately after SETFIRORBFREL PerformanceMetric "
												 "keyword %s.",
												 errorStr, routine, list[0]);
				/* AVCP
				list = FreeStringList( list );
				continue;
				*/
			}

			// Read either full identifiers or alias 
			strcpy( ts_id, list[2] );
			for( j = 3; j < nlist; j++ ) {
				strcat( ts_id, list[j] );
				strcat( ts_id, " " );
			}
			if( !strcasecmp( list[1], "RBFELEVATION" ) ) {
				_rbf_elev = (HourTS*)TSList::getTSFromList( 
					ts_id );
				if( _rbf_elev == NULL ) {
					/* AVCP totErrs++;
	                               PrintError( routine, */
	                               logMessageWithArgsAndExitOnError( 
				       FATAL_LEVEL, "%s (%s) - "
				       "Troubles setting RBF elevation timeseries"
				       " \"%s\" on SETFIRORBFREL '%s.'", errorStr,
				       routine, list[2], _id );
					/* AVCP
					list = FreeStringList( list );
					continue;
					*/
				}
			}
			else {
				/* AVCP totErrs++;
	                        PrintError( routine, */
	                        logMessageWithArgsAndExitOnError( FATAL_LEVEL,
				"%s (%s) - Keyword RBFELEVATION "
				"and timeseries identifier required "
				"immediately after SETFIRORBFREL PerformanceMetric "
				"keyword %s.", errorStr, routine, list[0] );
				// Even though the time series keyword failed, 
				// we'll test for the alias name and the ability
				// to set the time series.
				_rbf_elev = (HourTS*)TSList::getTSFromList( 
					ts_id );
				if( _rbf_elev == NULL ) {
					/* AVCP totErrs++;
	                                PrintError( routine, */
	                               logMessageWithArgsAndExitOnError( 
				       FATAL_LEVEL, "%s (%s) - Troubles "
				       "setting release timeseries \"%s\" on "
				       "SETFIRORBFREL '%s.'", errorStr, routine,
				       list[2], _id );
				}
				/* AVCP
				list = FreeStringList( list );
				continue;
				*/
			}
			list = FreeStringList( list );
			continue;
		}

		else if( !strncasecmp( list[0], "START", 5 ) ) {
			// We have a carryover START value
			if( !strcasecmp( list[0], "STARTVOLUME" ) ) {
				tempVal = (double)atof( list[1] );
				// Check for near MISSING values, which we will
				// handle as MISSING values.
				if( tempVal != MISSING ) {
					tempVal *= lfactor;
					if( tempVal < -997.9 && 
						tempVal > -999.1 ) {
						tempVal = MISSING;
					}
				}
			        if( tempVal == MISSING ) {
			  	   // We cannot have this value
			   	   /*AVCP totErrs++;*/
				   /*AVCP PrintError( routine,*/
				   logMessageWithArgsAndExitOnError( FATAL_LEVEL,
				   "%s (%s) - %s cannot handle special cases based"
			   	   " on MISSING or near-MISSING values. "
				    "\"%s\" causes this problem for %s %s %s.",
			            errorStr, routine, _type, re_list[i],
			      	   _owner->_id, _id );
			        }
				// _initialVolume=tempVal;
                    _initial_value = tempVal;
                    continue; 
			}
			
				tempVal = (double)atof(list[1]);
			if( tempVal != MISSING ) {
				tempVal *= ffactor;
				// Check for near MISSING values, which we will
				// handle as MISSING values.
				if( tempVal < -997.9 && 
					tempVal > -999.1 ) {
					tempVal = MISSING;
				}
			}
		}

		else if( !strcasecmp( list[0], "RMIN" ) ) {
				tempVal = (double)atof( list[1] );
				// Check for near MISSING values, which we will
				// handle as MISSING values.
				if( tempVal != MISSING ) {
					tempVal *= ffactor;
					if( tempVal < -997.9 && 
						tempVal > -999.1 ) {
						tempVal = MISSING;
					}
				}
			        if( tempVal == MISSING ) {
			  	   // We cannot have this value
			   	   /*AVCP totErrs++;*/
				   /*AVCP PrintError( routine,*/
				   logMessageWithArgsAndExitOnError( FATAL_LEVEL,
				   "%s (%s) - %s cannot handle special cases based"
			   	   " on MISSING or near-MISSING values. "
				    "\"%s\" causes this problem for %s %s %s.",
			            errorStr, routine, _type, re_list[i],
			      	   _owner->_id, _id );
			        }
				_Rmin=tempVal;
				continue; 
	        }

 		// Handle keyword Firo_PERFORMANCE_METRIC
			else if (!strcasecmp(list[0], "PERFORMANCE_METRIC"))
			{
				// Extract table sublist
				sub_list = GetSubStringList(&re_list[i], n_items - i,
											"PERFORMANCE_METRIC", &nsublist, RETURN_NO_KEYWORDS);
				if (sub_list == NULL || nsublist == 0)
				{
					// totErrs++;
					if (sub_list != NULL)
					{
						sub_list = FreeStringList(sub_list);
					}
					else
					{
						// We found nothing between TABLE and
						// ENDTABLE.  Skip the ENDTABLE line.
						i++;
					}
					/*AVCP PrintError( routine, */
					logMessageWithArgsAndExitOnError(FATAL_LEVEL,
													 "%s (%s) - Troubles forming sub_list for "
													 "table values for %s %s %s.  Does "
													 "\"ENDTABLE\" exist?",
													 errorStr, routine, _type, _owner->_id, _id);
					/*AVCP continue;*/
				}

				// if (buildTable(sub_list, nsublist))
				// {
				// 	// Table build failed.
				// 	// totErrs++;
				// 	/*AVCP PrintError( routine,*/
				// 	logMessageWithArgsAndExitOnError(FATAL_LEVEL,
				// 									 "%s %s Table not successfully read. (%s %s %s)",
				// 									 errorStr, routine, getType(), _owner->getID(), _id);
				// }

				// Increment beyond TABLE sub_list
				i += (nsublist + 1);
				sub_list = FreeStringList(sub_list);
				continue;
			}
	}
	// Freeing memory
	if ( list ) {
		list = FreeStringList( list );
	}

	/*AVCP if ( totErrs > 0 ) {
		return( STATUS_FAILURE );
	}*/

	// We have to write the carryover to the CO array at the System
	// level...
	setCOstring();

	_is_constructed = 1;
	return( STATUS_SUCCESS );
}

// int calcPerformanceMax::buildTable(char **strTbl, int nlines)
// {
//     char routine[]="(calcPerformanceMax::buildTable) -", **list=NULL;

//     int n_col, nlist = 0;

//     // START: Handle the columns------------------------------{
//     //   Parse them and count them
//     list = BreakStringList( strTbl[0], " \n\t", DELIM_SKIP_BLANKS, &nlist );
// 	if (nlist != FiroRBFParams::NCOLFiroRBFPARAMS || list == NULL)
// 	{
//         if( list )
//         {
//             list = FreeStringList( list );
//         }
//         /*AVCP PrintError( routine, */
//         logMessageWithArgsAndExitOnError( FATAL_LEVEL,
//         "%s %s Troubles getting data for %s '%s'.", errorStr, routine,
//         getType(), _id );
//         //return( STATUS_FAILURE );
//     }
//     list = FreeStringList( list );

//     // Convert the indexes to an array of doubles, converting units as
//     // necessary.
//     int i, j;

//     // END: Handle the columns------------------------------}
    
//     // START: Handle the rows and values--------------------{

//     // Based on the number of columns and nlines - 1, size an array of doubles
//     // to contain the table values.
//     int n_row = nlines;

//     for( i=0; i<nlines; i++ )
//     {
//         //   Parse them and count them
//         list = BreakStringList( strTbl[i], " \n\t", DELIM_SKIP_BLANKS, &nlist );
// 		if (nlist != FiroRBFParams::NCOLFiroRBFPARAMS)
// 		{
//             if( list )
//             {
//                 list = FreeStringList( list );
//             }
//             /*AVCP PrintError( routine,*/
// 	    logMessageWithArgsAndExitOnError( FATAL_LEVEL,
// 	    "%s %s Number of columns (%d) and number of data "
//             "fields on row %d (%d) do not agree. (%s %s %s)", errorStr, routine,
// 	    n_col, i, nlist - 1, getType(), _owner->getID(),_id );
//             //return( STATUS_FAILURE );
//         }
    
//         // Handle the values.  Use j=1 to reference the second value on the
//         // line (the first is the row index).
//         for( j=1; j<nlist; j++ )
//         {
//             // Since the array starts with index = 0, it is necessary to
//             // calculate the index with appropriate offsets.

//             // Values are from either a time series or a component state.
//             if( !IsDouble( list[j] ) )
//             {
//                 //totErrs++;
//                 /*AVCP PrintError( routine, */
// 		logMessageWithArgsAndExitOnError( FATAL_LEVEL,
// 	        "%s %s Table values must be "
//                 "numerical values for %s %s %s.", errorStr, routine, getType(),
//                 _owner->getID(), _id );
//             }
//         }

// 		// papulate the FiroRBFParams array
// 		FiroRBFParams rbfp;
// 		rbfp.R = atof(list[0]) * _tableConv;
// 		rbfp.t00 = atof(list[1]);
// 		rbfp.tr0 = atof(list[2]);
// 		rbfp.l00 = atof(list[3]);
// 		rbfp.lr0 = atof(list[4]);

// 		rbfp.t01 = atof(list[5]);
// 		rbfp.tr1 = atof(list[6]);
// 		rbfp.l01 = atof(list[7]);
// 		rbfp.lr1 = atof(list[8]);

// 		rbfp.t02 = atof(list[9]);
// 		rbfp.tr2 = atof(list[10]);
// 		rbfp.l02 = atof(list[11]);
// 		rbfp.lr2 = atof(list[12]);

// 		_table.push_back(rbfp);
//         // Free the list variable
//         list = FreeStringList( list );
//     }

//     // END: Handle the rows and values--------------------}

//     return( STATUS_SUCCESS );

// /*  ==============  Statements containing RCS keywords:  */
// /*  ===================================================  */


// /*  ==============  Statements containing RCS keywords:  */
// {static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_construct.cxx,v $";
//  static char rcs_id2[] = "$Id: calcPerformanceMax_construct.cxx,v 1.2 2006/10/26 15:11:39 hsu Exp $";}
// /*  ===================================================  */

// }
//------------------------------------------------------------------------------

    //------------------------------------------------------------------------------

    calcPerformanceMax::calcPerformanceMax(Reservoir * owner) : ReservoirPerformance(owner)
    {
        initialize();
    }

    calcPerformanceMax::calcPerformanceMax(const calcPerformanceMax &perf, Reservoir *owner) : ReservoirPerformance(perf, owner)
    {
        char routine[] = "calcPerformanceMax::calcPerformanceMax";

        initialize();

        // Copy doubles...
        // _initialVolume = perf._initialVolume;
        // _Rmin = perf._Rmin;
        _initial_value = perf._initial_value;

        // Copy tables...
        // _table = perf._table;

        /*  ==============  Statements containing RCS keywords:  */
        /*  ===================================================  */

        /*  ==============  Statements containing RCS keywords:  */
        {
            static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_Constructors.cxx,v $";
            static char rcs_id2[] = "$Id: calcPerformanceMax_Constructors.cxx,v 1.2 2006/10/26 15:11:27 hsu Exp $";
        }
        /*  ===================================================  */
    }
//------------------------------------------------------------------------------

//
//------------------------------------------------------------------------------


calcPerformanceMax *calcPerformanceMax::copy(Component *owner)
{
    calcPerformanceMax *perf = NULL;
    perf = new calcPerformanceMax(*this, (Reservoir *)owner);
    perf->_isCopy = 1;
    return (perf);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_copy.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_copy.cxx,v 1.2 2006/10/26 15:11:42 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//
//------------------------------------------------------------------------------

calcPerformanceMax::~calcPerformanceMax()
{
    freeDataSpace();

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_Destructor.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_Destructor.cxx,v 1.2 2006/10/26 15:11:30 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//
//------------------------------------------------------------------------------

int calcPerformanceMax::freeDataSpace()
{
    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_freeDataSpace.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_freeDataSpace.cxx,v 1.2 2006/10/26 15:11:45 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//------------------------------------------------------------------------------


int calcPerformanceMax::initialize()
{
    char routine[] = "calcPerformanceMax::initialize";
    strcpy(_type, "SETFIRORBFREL");
   
    _group_id = RELEASE_PerformanceMetric;

    _hasStates = 1;

    _isCopy = 0;

    _mode = NORMAL;
    _initial_value = MISSING;
    // _initialVolume = MISSING;
    // _Rmin = MISSING;

    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_initialize.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_initialize.cxx,v 1.2 2006/10/26 15:11:47 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//------------------------------------------------------------------------------

int calcPerformanceMax::print(FILE *fp)
{
    char routine[] = "(calcPerformanceMax::print) - ";
    int i;
    TSDate date, start;
    TSIdent id;

    if (fp == NULL)
    {
        /*AVCP PrintWarning( 1, routine,*/
        logMessageWithArgsAndExitOnError(FATAL_LEVEL,
                                         "%s %s Cannot print calcPerformanceMax info - null FILE*.",
                                         errorStr, routine);
        /*AVCP return( STATUS_FAILURE );*/
    }

    // Print self id
    fprintf(fp, "Start of \"%s %s %s\" information.\n\n", _type,
            _owner->_id, _id);

    // Rmin
    if (_Rmin == MISSING)
    {
        fprintf(fp, "No _Rmin exists.\n");
    }
    else
    {
        fprintf(fp, "_Rmin is %f.\n",
                _Rmin);
    }

    // _initialVolume
    if (_initialVolume == MISSING)
    {
        fprintf(fp, "No _initialVolume exists.\n");
    }
    else
    {
        fprintf(fp, "_initialVolume is %f.\n",
                _initialVolume);
    }

    for (auto p : _table)
    {
        fprintf(fp, "table: %f %f %f %f %f \n", p.R, p.t00, p.tr0, p.l00, p.lr0);
    }
    // End identifier
    fprintf(fp, "End of \"%s %s %s\" information.\n\n", _type, _owner->_id,
            _id);

    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_print.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_print.cxx,v 1.2 2006/10/26 15:11:50 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//
//------------------------------------------------------------------------------

void calcPerformanceMax ::setInactiveState()
{
    // Reinitialize as inactive carryover values
    _Rmin = 0;
    _initialVolume = MISSING;

    _Active = 0;

    return;
}

int calcPerformanceMax ::setCOstring()
{
    char routine[] = "calcPerformanceMax::setCOstring";
    char future[9] = "*FUTURE*";
    char COtype[13] = "ResPerf";
    char rmin_Str[17] = "MISSINGX", initialVolume_Str[17] = "MISSINGX",
         future_str[81], value_str[33];
    char temp_str[54 + 33 + 80 + 1]; // Labels, values, future space, end

    // Prepare value portion of the string.  The string defaults to MISSINGX
    // but overwrite it with the real value if the variable is not MISSING.
    if (_Rmin != MISSING)
    {
        // There really should be no way to have _remainingVol=MISSING,
        // but we check just in case.
        sprintf(rmin_Str, "%16f", _Rmin);
    }
    if (_initialVolume != MISSING)
    {
        // There really should be no way to have _startInflow=MISSING,
        // but we check just in case.
        sprintf(initialVolume_Str, "%16f", _initialVolume);
    }

    sprintf(value_str, "%16.16s%16.16s", rmin_Str, initialVolume_Str);
    value_str[32] = '\0';

    // Prepare future place holders
    sprintf(future_str,
            "%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s", future,
            future, future, future, future, future, future, future, future, future);
    future_str[80] = '\0';

    // Prepare the full string
    COtype[6] = '\0';
    sprintf(temp_str,
            "%-12.12s%-12.12s%6.6s%-12.12s%-12.12s%32.32s%80.80s",
            COtype, _id, "-99999", "SETFIRORBFREL", _owner->_id, value_str,
            future_str);

    // Write the string to the system CO string
    if (ResJSys::addCOString(temp_str))
    {
        /*AVCP PrintWarning( 1, routine, */
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                                         "%s (%s) - Troubles adding carryover data to CO array.",
                                         warnStr, routine);
        return (STATUS_FAILURE);
    }

    return (STATUS_SUCCESS);
}

int calcPerformanceMax ::setCOstring(TSDate &cur_date)
{
    char routine[] = "calcPerformanceMax::setCOstring";
    int success;

    // CO is date dependent.  Prepare date appropriate values herein.
    // NOTE: This will be called at the end of a timestep.  Therefore, we
    //       want to use the ending values, which become the starting
    //       values for the next timestep to be solved, providing carryover
    //       for continuation at the next timestep.

    // Nothing to do with _remainingVol.
    // It has already been set appropriately, elsewhere.

    // Now that we have prepared the data required, according to the
    // cur_date, call setCOstring().
    success = setCOstring();

    return (success);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_SetGet.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_SetGet.cxx,v 1.2 2006/10/26 15:11:36 hsu Exp $";
    }
    /*  ===================================================  */
}
//------------------------------------------------------------------------------

//------------------------------------------------------------------------------

int calcPerformanceMax ::solvecalcPerformance_Max(TSDate &cur_date, int isPrimarySolution,
                                             double **group_val)
{
    char routine[] = "(calcPerformanceMax::calcPerformance_Max) -";

    double rel_value;
    double elev_value;
    double max_release;

    double max_pool_elevation;
    double min_pool_elevation;
    double max_Storage;
    double min_Storage;
    double normalized_month;
    double normalized_elevation;
    double normalized_diff_between_forecast_and_historical_inflow;

    double historical_inflow;
    double forecast_inflow;
    double diff_between_forecast_and_historical_inflow;
    double min_diff_between_forecast_and_historical_inflow;
    double max_diff_between_forecast_and_historical_inflow;

    int counter = 0;
    TSDate prev_date = _owner->_prev_date;

    // Set _Active to 1
    _Active = 1;
    std::cerr << "say hi if this is changing " << "hi" << std::endl;
    std::cerr << "PREVIOUS date = " << prev_date.toString() << std::endl;
    std::cerr << "current date = " << cur_date.toString() << std::endl;
    std::cerr << "current month = " << cur_date.getMonth() << std::endl;
    std::cerr << "Reservoir Id = " << _owner->getID() << std::endl;
    std::cerr << "Reservoir Total Inflow = " << _owner->getTotalInflow(cur_date) << std::endl;


    max_pool_elevation = (double)_owner->_elev_stor_tbl.getMax(0);
    min_pool_elevation = (double)_owner->_elev_stor_tbl.getMin(0);
 
    std::cerr << "RFV elev = " << _rbf_elev->getDataValue(cur_date) << std::endl;
    

 

    // rel_value = max_rel*RBFRelease(_rbf_elev->getDataValue(cur_date),cur_date.getMonth());
    // the following line would be wrong in a simulation excercise with new rules as the release amount should be dynamically adjusted based on the reservoir level
    // elev_value = _rbf_elev->getDataValue(cur_date);

    // a correct line would be:
    // elev_value = _owner->_prevPool;
    elev_value = (double)_owner->_prevPool;

    rel_value = calcPerformance_Max(normalized_elevation, normalized_month, normalized_diff_between_forecast_and_historical_inflow);
    std::cerr << "release = " << rel_value << std::endl;

    if (rel_value == MISSING)
    {
        // This should not happen, but . . .
        /* AVCP PrintWarning( 1, routine, */
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                                         "%s (%s) - Value returned from a SetRbfRel"
                                         " time series is MISSING - Setting to minimum "
                                         "release.",
                                         warnStr, routine);
        rel_value = _owner->_min_release;
    }

    // Check to see that this release is reasonable...
    else if (rel_value < _owner->_min_release)
    {
        /* AVCP PrintWarning( 1, routine, */
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                                         "%s (%s) - calcPerformanceMax %s on %s produced "
                                         "release that is less than the reservoir's minimum release "
                                         "(%f < %f). Setting release to minimum release.",
                                         warnStr, routine, _id, _owner->_id, rel_value,
                                         _owner->_min_release);

        rel_value = _owner->_min_release;
    }

    // What is set depends on who ( a ComboReservoirPerformance or a non-Combo ReservoirPerformance )
    // called this function.
    if (!group_val)
    {
        _owner->_release = rel_value;
    }
    else
    {
        *group_val[0] = rel_value;
        //		return( STATUS_SUCCESS );
    }

    /* AVCP PrintDebug( 5, routine */
    if (getFewsDebugFlag() > 9)
    {
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                                         "(%s) - Setting outflow for %s to %f on %s.", routine,
                                         _owner->_id, rel_value, cur_date.toString());
    }

    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_solveReservoirPerformance.cxx,v $";
        static char rcs_id2[] = "$Id: calcPerformanceMax_solveReservoirPerformance.cxx,v 1.2 2006/10/26 15:11:54 hsu Exp $";
    }
    /*  ===================================================  */
}

double calcPerformanceMax::calcPerformance_Max(double const &elev, double const &month, double const &forecast_diff) const
{
    double release = 0.0;
    double sum_of_weights = 0.0;
    double min_release = MISSING;
    double max_release = 0.0;
    double threshold_1 = 0.0;
    double threshold_2 = 0.0;
    // double threshold_3 = 0.0;

    int counter = 0;
    std::cerr << "inputs to RBFRelease " << std::endl;
    std::cerr << "elev = " << elev << std::endl;
    std::cerr << "month = " << month << std::endl;
    for (const auto &p : _table)
    {
        if (counter == 0)
        {
            max_release = p.R;
            threshold_1 = p.t00;
            threshold_2 = p.tr0;
            // threshold_3 = p.l00;
            std::cerr << " max_release = " << max_release << std::endl;

            std::cerr << " threshold_1 = " << threshold_1 << std::endl;
            std::cerr << " threshold_2 = " << threshold_2 << std::endl;
            // std::cerr << " threshold_3 = " << threshold_3 << std::endl;
            counter++;
        }
        else
        {
            std::cerr << counter << "          " << p.R << ' ' << std::endl;
            std::cerr << ' ' << p.t00 << ' ' << p.tr0 << ' ' << p.l00 << ' ' << p.lr0 << std::endl;
            std::cerr << ' ' << p.t01 << ' ' << p.tr1 << ' ' << p.l01 << ' ' << p.lr1 << std::endl;
            std::cerr << ' ' << p.t02 << ' ' << p.tr2 << ' ' << p.l02 << ' ' << p.lr2 << std::endl;

            sum_of_weights += p.R;
            counter++;
        }
    }
    std::cerr << "sum_of_weights= " << sum_of_weights << std::endl;
    counter = 0;
    for (const auto &p : _table)
    {
        if (counter == 0)
        {
            counter++;
        }
        else
        {
            // release += (p.R/sum_of_weights) * std::exp(-1 * (std::pow(month - p.t0, 2) / p.tr +
            // 								std::pow(elev - p.l0, 2) / p.lr));
            if (forecast_diff < threshold_1)
            {
                // assume this is drought
                release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t00) / p.tr0), 2) + std::pow(((elev - p.l00) / p.lr0), 2)));
                counter++;
            }
            else if (forecast_diff < threshold_1 && forecast_diff < threshold_2)
            {
                // assume this is normal condition
                //                 std::cerr << "in second else if " << std::endl;{
                release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t01) / p.tr1), 2) + std::pow(((elev - p.l01) / p.lr1), 2)));
                counter++;
            }
            else
            {
                // assume this is flood condition
                release += max_release * (p.R / sum_of_weights) * std::exp(-1 * (std::pow(((month - p.t02) / p.tr2), 2) + std::pow(((elev - p.l02) / p.lr2), 2)));
                counter++;
            }
        }
    }
    // std::cerr << " release , _Rmin, max(release, _Rmin) = " << release << "   " << _Rmin << "   " << std::max(release, _Rmin) << std::endl;
    // return std::max(release, _Rmin);
    return release;
}
//------------------------------------------------------------------------------
// calcPerformanceMax::transferCO - Transfers carry over parameters for a calcPerformanceMax
// 				ReservoirPerformance
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//
//------------------------------------------------------------------------------
// History:
//
// 11 Mar 2004	James R. VanShaar, Riverside Technology, Inc
//					Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description
//
// @params methOLD ReservoirPerformance object from old resj system definition (not used here)
// @params cOLD character string pointing to the portion of the old C array
//	   containing carryover for the active calcPerformanceMax ReservoirPerformance.
// @params cNEW character string pointing to the portion of the new C array
//	   containing carryover for the active calcPerformanceMax ReservoirPerformance.
// ############ Check the rest for applicability
// @returns ierr integer representing errors occuring or significant warnings:
//	   0 = no problems
//
//------------------------------------------------------------------------------


// int calcPerformanceMax ::transferCO(ReservoirPerformance *methOLD, char *cOLD, char *cNEW)

// //       _remainingVol, _startInflow, _startPool, _startRelease, _startWithdrawal
// // Currently (03/04) calcPerformanceMax carryover data consists of:
// //   1)  The remaining volume that has not been applied to the mass
// //   balance due to some form of constraint on the calculated inflow.
// //   This value will default to 0 if not specified by the user or
// //   actually determined to be otherwise during the constraining portion
// //   of solution.
// //   2)  The starting inflow to be used in constraining work.  If no
// //   constraints are applied, we still store this value.  If the inflow
// //   was unable to be calculated, the inflow simulated at the owning
// //   reservoir is used.
// //   3)  The starting pool, taken from an input timeseries.
// //   4)  The starting release, taken from an input timeseries.  If no
// //   timeseries exists, this will be MISSING.
// //   5)  The starting withdrawal, taken from an input timeseries.  If no
// //   timeseries exists, this will be MISSING.
// //
// //   Of the five, the first three are transferred directly, with no
// //   extra consideration.
// //   The last two will transfer directly, UNLESS, the old
// //   parameterization does not contain the related timeseries.

// {
//     // NOTE: The following variable definitions are based entirely on
//     //	only transferring INFLOWS unless otherwise stated.

//     int ierr = 0, length;
//     char routine[] = "calcPerformanceMax::transferCO", message[256], partA[256],
//          partB[256], *temp;
//     int numFloats = 3 + 3 + 1 + 3 + 3; // number of float positions in the C array
//                                        // used to store 'ReservoirPerformance', ReservoirPerformance_ID, the index
//                                        // to the next carryover the ReservoirPerformance type
//                                        // "SETWITHDRAW" and the owning Component id.
//     int numDataFloats = 2;             // Number of floating point values used to store
//                                        // one data value.
//                                        // NOTE: remainingVol requires twice this!

//     int remVI = (numFloats * sizeof(float)) + 2; // Defines the position
//                                                  // after all the labels and
//                                                  // the next index occupy 6
//                                                  // spaces
//     int inflI = remVI + 2 * numDataFloats * sizeof(float);
//     int poolI = inflI + numDataFloats * sizeof(float);
//     int relsI = poolI + numDataFloats * sizeof(float);
//     int withI = relsI + numDataFloats * sizeof(float);

//     // Simply copy the REMAININGVOL, STARTINFLOW, STARTPOOL value from the
//     // old to the new carryover array.
//     strncpy(&cNEW[remVI], &cOLD[remVI], 16);
//     strncpy(&cNEW[inflI], &cOLD[inflI], 8);
//     strncpy(&cNEW[poolI], &cOLD[poolI], 8);

//     // Handle any errors
//     if (ierr > 0)
//     {
//         sprintf(message, "calcPerformanceMax string copy error for %s.", _id);
//         /*AVCP length = strlen (message);
//         ResJ_fwrite( &length, message, ipr );*/
//         logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
//                                          "(%s) - %s", routine, message);
//     }

//     return ierr;

//     /*  ==============  Statements containing RCS keywords:  */
//     /*  ===================================================  */

//     /*  ==============  Statements containing RCS keywords:  */
//     {
//         static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/calcPerformanceMax_transferCO.cxx,v $";
//         static char rcs_id2[] = "$Id: calcPerformanceMax_transferCO.cxx,v 1.2 2006/10/26 15:11:57 hsu Exp $";
//     }
//     /*  ===================================================  */
// }
