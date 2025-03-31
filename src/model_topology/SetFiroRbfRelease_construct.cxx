//------------------------------------------------------------------------------
// SetFiroRbfRelease::construct - Reads a stringlist and constructs release ts. 
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 12 Feb 2004	James R. VanShaar, RTi	Created initial version.
//
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------
#include "resj_main.h"
#include "SetFiroRbfRelease.h"
#include "ResJSys.h"		// Required to use ResJSys::getIPR to call 
				// ResJ_ccwrite()

int SetFiroRbfRelease::construct(char **re_list, int n_items)
{
	char routine[]="SetFiroRbfRelease::construct", **list=NULL, temp[MAXC],
		**sub_list = NULL, ts_id[MAXC] = "";
	int i, j, nlist=0, nsublist = 0, table_found = 0, totErrs = 0, 
		WarnedOnce = 0;
	double ffactor=1,lfactor=1,vfactor=1,tempVal;

	if( Method::getUnitType() == ENGLISH ) {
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
		//  this method would be an rbf elevation time series.
		if( !strcasecmp( list[0], "TSINPUT" ) ) {
			if ( nlist < 3 ) {
				/* AVCP totErrs++;
	                        PrintError( routine, */
				logMessageWithArgsAndExitOnError(FATAL_LEVEL,
												 "%s (%s) - Keyword RBFELEVATION "
												 "and timeseries identifier required "
												 "immediately after SETFIRORBFREL method "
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
				"immediately after SETFIRORBFREL method "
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
				_initialVolume=tempVal;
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

 		// Handle keyword Firo_RBF_Release_Params
			else if (!strcasecmp(list[0], "RBF_RELEASE_PARAMS"))
			{
				// Extract table sublist
				sub_list = GetSubStringList(&re_list[i], n_items - i,
											"RBF_RELEASE_PARAMS", &nsublist, RETURN_NO_KEYWORDS);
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

				if (buildTable(sub_list, nsublist))
				{
					// Table build failed.
					// totErrs++;
					/*AVCP PrintError( routine,*/
					logMessageWithArgsAndExitOnError(FATAL_LEVEL,
													 "%s %s Table not successfully read. (%s %s %s)",
													 errorStr, routine, getType(), _owner->getID(), _id);
				}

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

int SetFiroRbfRelease::buildTable(char **strTbl, int nlines)
{
    char routine[]="(SetFiroRbfRelease::buildTable) -", **list=NULL;

    int n_col, nlist = 0;

    // START: Handle the columns------------------------------{
    //   Parse them and count them
    list = BreakStringList( strTbl[0], " \n\t", DELIM_SKIP_BLANKS, &nlist );
	if (nlist != FiroRBFParams::NCOLFiroRBFPARAMS || list == NULL)
	{
        if( list )
        {
            list = FreeStringList( list );
        }
        /*AVCP PrintError( routine, */
        logMessageWithArgsAndExitOnError( FATAL_LEVEL,
        "%s %s Troubles getting data for %s '%s'.", errorStr, routine,
        getType(), _id );
        //return( STATUS_FAILURE );
    }
    list = FreeStringList( list );

    // Convert the indexes to an array of doubles, converting units as
    // necessary.
    int i, j;

    // END: Handle the columns------------------------------}
    
    // START: Handle the rows and values--------------------{

    // Based on the number of columns and nlines - 1, size an array of doubles
    // to contain the table values.
    int n_row = nlines;

    for( i=0; i<nlines; i++ )
    {
        //   Parse them and count them
        list = BreakStringList( strTbl[i], " \n\t", DELIM_SKIP_BLANKS, &nlist );
		if (nlist != FiroRBFParams::NCOLFiroRBFPARAMS)
		{
            if( list )
            {
                list = FreeStringList( list );
            }
            /*AVCP PrintError( routine,*/
	    logMessageWithArgsAndExitOnError( FATAL_LEVEL,
	    "%s %s Number of columns (%d) and number of data "
            "fields on row %d (%d) do not agree. (%s %s %s)", errorStr, routine,
	    n_col, i, nlist - 1, getType(), _owner->getID(),_id );
            //return( STATUS_FAILURE );
        }
    
        // Handle the values.  Use j=1 to reference the second value on the
        // line (the first is the row index).
        for( j=1; j<nlist; j++ )
        {
            // Since the array starts with index = 0, it is necessary to
            // calculate the index with appropriate offsets.

            // Values are from either a time series or a component state.
            if( !IsDouble( list[j] ) )
            {
                //totErrs++;
                /*AVCP PrintError( routine, */
		logMessageWithArgsAndExitOnError( FATAL_LEVEL,
	        "%s %s Table values must be "
                "numerical values for %s %s %s.", errorStr, routine, getType(),
                _owner->getID(), _id );
            }
        }

		// papulate the FiroRBFParams array
		FiroRBFParams rbfp;
		rbfp.R = atof(list[0]) * _tableConv;
		rbfp.t00 = atof(list[1]);
		rbfp.tr0 = atof(list[2]);
		rbfp.l00 = atof(list[3]);
		rbfp.lr0 = atof(list[4]);

		rbfp.t01 = atof(list[5]);
		rbfp.tr1 = atof(list[6]);
		rbfp.l01 = atof(list[7]);
		rbfp.lr1 = atof(list[8]);

		rbfp.t02 = atof(list[9]);
		rbfp.tr2 = atof(list[10]);
		rbfp.l02 = atof(list[11]);
		rbfp.lr2 = atof(list[12]);

		_table.push_back(rbfp);
        // Free the list variable
        list = FreeStringList( list );
    }

    // END: Handle the rows and values--------------------}

    return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetFiroRbfRelease_construct.cxx,v $";
 static char rcs_id2[] = "$Id: SetFiroRbfRelease_construct.cxx,v 1.2 2006/10/26 15:11:39 hsu Exp $";}
/*  ===================================================  */

}
