//------------------------------------------------------------------------------
// Table Set/Get routines.
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:
//
//------------------------------------------------------------------------------
// History:
// 
// 07 Apr 1998	Matthew J. Rutherford, Riverside Technology, inc
//					Created initial version.
// 28 Apr 1998	Daniel Weiler, RTi	Added getMin and getMax.
//------------------------------------------------------------------------------
// Variables:	I/O	Description		
//
//
//------------------------------------------------------------------------------
#include "resj/Table.h"
#include "resj_main.h"

char* Table::getID()
{
    return(_id);
}

int Table::getNRows() const
{
    return(_rows);
}

double Table::getMax(int pos) const
{
    if (pos == GETCOLUMN_1) {
        return(_col_1[_rows-1]);
    }
    else {
        return(_col_2[_rows-1]);
    }
}

double Table::getMin(int pos) const
{
    if (pos == GETCOLUMN_1) {
        return(_col_1[0]);
    }
    else {
        return(_col_2[0]);
    }
}

int Table::setID(char* id)
{
    if (strlen(id) >= MAXC) {
        return(STATUS_FAILURE);
    }
    strcpy(_id, id);
    return(STATUS_SUCCESS);
}
