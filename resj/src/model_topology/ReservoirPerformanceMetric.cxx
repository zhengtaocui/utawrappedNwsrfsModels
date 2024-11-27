//------------------------------------------------------------------------------

//------------------------------------------------------------------------------
#include "ReservoirPerformance.h"

ReservoirPerformance ::ReservoirPerformance(Reservoir *owner) : PerformanceMetric()
{
	initialize();
	_owner = owner;
}

ReservoirPerformance :: ReservoirPerformance( const ReservoirPerformance& perf, Reservoir* owner ) : 
	PerformanceMetric( perf )
{
	char	routine[]="ReservoirPerformance :: ReservoirPerformance";

	initialize();

	_owner = owner; 


/*  ==============  Statements containing RCS keywords:  */
/*  ===================================================  */


/*  ==============  Statements containing RCS keywords:  */
{static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReservoirPerformance_Constructors.cxx,v $";
 static char rcs_id2[] = "$Id: ReservoirPerformance_Constructors.cxx,v 1.3 2006/10/26 15:29:43 hsu Exp $";}
/*  ===================================================  */

}


ReservoirPerformance ::~ReservoirPerformance()
{

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReservoirPerformance_Destructor.cxx,v $";
        static char rcs_id2[] = "$Id: ReservoirPerformance_Destructor.cxx,v 1.2 2006/10/26 15:29:46 hsu Exp $";
    }
    /*  ===================================================  */
}


int ReservoirPerformance ::initialize()
{
    char routine[] = "ComboPerformance :: initialize";
    _owner = NULL;
    return (STATUS_SUCCESS);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReservoirPerformance_initialize.cxx,v $";
        static char rcs_id2[] = "$Id: ReservoirPerformance_initialize.cxx,v 1.3 2006/10/26 15:29:53 hsu Exp $";
    }
    /*  ===================================================  */
}


Reservoir *ReservoirPerformance ::getOwner()
{
    return (_owner);

    /*  ==============  Statements containing RCS keywords:  */
    /*  ===================================================  */

    /*  ==============  Statements containing RCS keywords:  */
    {
        static char rcs_id1[] = "$Source: /fs/hseb/ob81/ohd/ofs/src/resj_topology/RCS/ReservoirPerformance_SetGet.cxx,v $";
        static char rcs_id2[] = "$Id: ReservoirPerformance_SetGet.cxx,v 1.2 2006/10/26 15:29:49 hsu Exp $";
    }
    /*  ===================================================  */
}
