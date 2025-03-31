//------------------------------------------------------------------------------

//------------------------------------------------------------------------------
#include "ReachPerformance.h"

ReachPerformance ::ReachPerformance(Reach *owner) : PerformanceMetric()
{
	initialize();
	_owner = owner;
}

ReachPerformance :: ReachPerformance( const ReachPerformance& perf, Reach* owner ) : 
	PerformanceMetric( perf )
{
	char	routine[]="ReachPerformance :: ReachPerformance";

	initialize();

	_owner = owner; 


/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReachPerformance_Constructors.cxx,v $";
 static char rcs_id2[] = "$Id: ReachPerformance_Constructors.cxx,v 1.3 2006/10/26 15:29:43 hsu Exp $";}
/*  ===================================================  */

}


ReachPerformance ::~ReachPerformance()
{

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReachPerformance_Destructor.cxx,v $";
        static char rcs_id2[] = "$Id: ReachPerformance_Destructor.cxx,v 1.2 2006/10/26 15:29:46 hsu Exp $";
    }
    /*  ===================================================  */
}


int ReachPerformance ::initialize()
{
    char routine[] = "ComboPerformance :: initialize";
    _owner = NULL;
    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReachPerformance_initialize.cxx,v $";
        static char rcs_id2[] = "$Id: ReachPerformance_initialize.cxx,v 1.3 2006/10/26 15:29:53 hsu Exp $";
    }
    /*  ===================================================  */
}


Reach *ReachPerformance ::getOwner()
{
    return (_owner);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReachPerformance_SetGet.cxx,v $";
        static char rcs_id2[] = "$Id: ReachPerformance_SetGet.cxx,v 1.2 2006/10/26 15:29:49 hsu Exp $";
    }
    /*  ===================================================  */
}
