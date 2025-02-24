//------------------------------------------------------------------------------
// SetRbfRelease::SetRbfRelease - Constructors.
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
#include "SetRbfRelease.h"

SetRbfRelease::SetRbfRelease( Reservoir* owner ) : ReservoirMethod( owner )
{
	initialize();
}

SetRbfRelease::SetRbfRelease( const SetRbfRelease& meth, Reservoir* owner ) : 
	ReservoirMethod( meth, owner )
{
	char	routine[]="SetRbfRelease::SetRbfRelease";

	initialize();

	// Copy doubles...
	_initialVolume = meth._initialVolume;
	_Rmin = meth._Rmin;

	// Copy tables...
	_table = meth._table;


/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetRbfRelease_Constructors.cxx,v $";
 static char rcs_id2[] = "$Id: SetRbfRelease_Constructors.cxx,v 1.2 2006/10/26 15:11:27 hsu Exp $";}
/*  ===================================================  */

}
