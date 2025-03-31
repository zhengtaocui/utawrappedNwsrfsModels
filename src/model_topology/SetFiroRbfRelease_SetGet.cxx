//------------------------------------------------------------------------------
// SetFiroRbfRelease :: SetGet - Set/gets for data members.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 12 Feb 2004	James R. VanShaar, RTi	Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------
#include "resj_main.h"
#include "SetFiroRbfRelease.h"
#include "ResJSys.h"

void SetFiroRbfRelease :: setInactiveState()
{
	// Reinitialize as inactive carryover values
	_Rmin = 0;
	_initialVolume = MISSING;

	_Active = 0;

	return;
}

int SetFiroRbfRelease :: setCOstring( )
{
	char routine[]="SetFiroRbfRelease::setCOstring";
	char future[9]="*FUTURE*";
	char COtype[13]="METHOD";
	char rmin_Str[17]="MISSINGX", initialVolume_Str[17]="MISSINGX", 
		future_str[81], value_str[33];
	char temp_str[54+33+80+1];	// Labels, values, future space, end

	// Prepare value portion of the string.  The string defaults to MISSINGX
	// but overwrite it with the real value if the variable is not MISSING.
	if( _Rmin != MISSING ) {
		// There really should be no way to have _remainingVol=MISSING,
		// but we check just in case.
		sprintf( rmin_Str, "%16f", _Rmin );
	}
	if( _initialVolume != MISSING ) {
		// There really should be no way to have _startInflow=MISSING,
		// but we check just in case.
		sprintf( initialVolume_Str, "%16f", _initialVolume );
	}

	sprintf( value_str, "%16.16s%16.16s", rmin_Str, initialVolume_Str );
	value_str[32] = '\0';
	
	// Prepare future place holders
	sprintf(future_str, 
		"%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s%8.8s", future,
		future,future,future,future,future,future,future,future,future);
	future_str[80] = '\0';

	// Prepare the full string
	COtype[6] = '\0';
	sprintf(temp_str,
			"%-12.12s%-12.12s%6.6s%-12.12s%-12.12s%32.32s%80.80s",
			COtype, _id, "-99999", "SETFIRORBFREL", _owner->_id, value_str,
			future_str);

	// Write the string to the system CO string
	if( ResJSys::addCOString( temp_str ) ) {
		/*AVCP PrintWarning( 1, routine, */
	        logMessageWithArgsAndExitOnError( DEBUG_LEVEL,
		"%s (%s) - Troubles adding carryover data to CO array.",
	        warnStr, routine );
		return( STATUS_FAILURE );
	}

	return( STATUS_SUCCESS );
}

int SetFiroRbfRelease :: setCOstring( TSDate& cur_date )
{
	char routine[]="SetFiroRbfRelease::setCOstring";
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
	
	return( success );


/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetFiroRbfRelease_SetGet.cxx,v $";
 static char rcs_id2[] = "$Id: SetFiroRbfRelease_SetGet.cxx,v 1.2 2006/10/26 15:11:36 hsu Exp $";}
/*  ===================================================  */

}
