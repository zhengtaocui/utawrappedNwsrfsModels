//------------------------------------------------------------------------------
// SetFiroRbfRelease::initialize - initialized instance data members.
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

int SetFiroRbfRelease::initialize()
{
	char routine[] = "SetFiroRbfRelease::initialize";
	strcpy(_type, "SETFIRORBFREL");
	// _group_id = INFLOW_METHOD;
	_group_id = RELEASE_METHOD;

	_hasStates=1;

	_isCopy = 0;

	_mode = NORMAL;

	_initialVolume = MISSING;
	_Rmin = MISSING;

	return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetFiroRbfRelease_initialize.cxx,v $";
 static char rcs_id2[] = "$Id: SetFiroRbfRelease_initialize.cxx,v 1.2 2006/10/26 15:11:47 hsu Exp $";}
/*  ===================================================  */

}
