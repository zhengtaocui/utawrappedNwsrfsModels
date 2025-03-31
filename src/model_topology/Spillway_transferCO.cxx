//------------------------------------------------------------------------------
// Spillway::transferCO - Transfers carry over parameters for a Spillway method
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file. 
//------------------------------------------------------------------------------
// History:
// 15 Jan 2003	James R. VanShaar, RTi	Created initial version.
//------------------------------------------------------------------------------

#include <string.h>
#include "resj_main.h"
#include "ResJSys.h"
#include "Spillway.h"

int Spillway::transferCO(Method* methOLD, char* cOLD, char* cNEW)
{
    int ierr = 0;
    char routine[] = "Spillway::transferCO";
    char message[256];

    // Number of float positions in the C array used to store 'METHOD', method_ID, 
    // the index to the next carryover the method type "SPILLWAY" and the owning Component id
    int numFloats = 3+3+1+3+3;
    
    // Defines position after labels and next index
    int index = (numFloats * sizeof(float)) + 2;

    // Copy the INITIALSPILL value from old to new carryover array
    strncpy(&cNEW[index], &cOLD[index], 8);

    // Handle any errors
    if (ierr > 0) {
        sprintf(message, "Spillway string copy error for %s.", _id);
        logMessageWithArgsAndExitOnError(DEBUG_LEVEL, "(%s) - %s", routine, message);
    }

    return ierr;
}

