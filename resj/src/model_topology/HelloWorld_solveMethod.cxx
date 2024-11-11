//------------------------------------------------------------------------------
// HelloWorld::solveMethod - Solver for the HelloWorld method.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 16 Feb 2004	James R. VanShaar,	Riverside Technology, inc
//					Created initial version.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------
#include "resj_main.h"
#include "HelloWorld.h"
#include "ResJSys.h"


int HelloWorld :: solveMethod( TSDate& cur_date, int isPrimarySolution,
	double** group_val )
{
	char routine[] = "(HelloWorld::solveMethod) -";

	TSDate prev_date = _owner->_prev_date;

	// Set _Active to 1
	_Active = 1;

        std::cerr << "Hello World!" << std::endl;

	return( STATUS_SUCCESS );

/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/HelloWorld_solveMethod.cxx,v $";
 static char rcs_id2[] = "$Id: HelloWorld_solveMethod.cxx,v 1.2 2006/10/26 15:11:54 hsu Exp $";}
/*  ===================================================  */

}

