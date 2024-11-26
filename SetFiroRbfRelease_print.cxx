//------------------------------------------------------------------------------
// SetFiroRbfRelease::print - printd instance data members.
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

int SetFiroRbfRelease::print( FILE* fp )
{
	char routine[] = "(SetFiroRbfRelease::print) - ";
	int i;
	TSDate date, start;
	TSIdent id;


	if( fp == NULL ) {
		/*AVCP PrintWarning( 1, routine,*/
	        logMessageWithArgsAndExitOnError( FATAL_LEVEL,
	        "%s %s Cannot print SetFiroRbfRelease info - null FILE*.",
		errorStr, routine );
		/*AVCP return( STATUS_FAILURE );*/
	}

	// Print self id
 	fprintf( fp, "Start of \"%s %s %s\" information.\n\n", _type, 
		_owner->_id, _id );

	// Rmin
	if( _Rmin == MISSING ) {
		fprintf( fp, "No _Rmin exists.\n" );
	}
	else {
		fprintf( fp, "_Rmin is %f.\n",
		      _Rmin );
	}

	// _initialVolume
	if( _initialVolume == MISSING ) {
		fprintf( fp, "No _initialVolume exists.\n" );
	}
	else {
		fprintf( fp, "_initialVolume is %f.\n",
		      _initialVolume );
	}

	for ( auto p : _table )
	{
                fprintf( fp, "table: %f %f %f %f %f \n", p.R, p.t00, p.tr0, p.l00, p.lr0 ); 
	}
	// End identifier
 	fprintf( fp, "End of \"%s %s %s\" information.\n\n", _type, _owner->_id, 
		_id );

	return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/SetFiroRbfRelease_print.cxx,v $";
 static char rcs_id2[] = "$Id: SetFiroRbfRelease_print.cxx,v 1.2 2006/10/26 15:11:50 hsu Exp $";}
/*  ===================================================  */

}
