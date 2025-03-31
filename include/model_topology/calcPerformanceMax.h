#ifndef CALCPERFORMANCEMAX_H
#define CALCPERFORMANCEMAX_H

#include "ReservoirPerformance.h"

class calcPerformanceMax : public ReservoirPerformance {

public:
    calcPerformanceMax( Reservoir* owner );
    calcPerformanceMax( const calcPerformanceMax& perf, Reservoir* owner );
    virtual ~calcPerformanceMax();

    virtual calcPerformanceMax* copy( Component* owner );
    virtual int construct( char** re_list, int n_items );
    virtual int freeDataSpace();
    virtual int print( FILE* fp );
    virtual int setCOstring();
    virtual int setCOstring( TSDate& cur_date );
    virtual void setInactiveState();
    virtual int solvePerformance_Max(TSDate& cur_date, int isPrimarySolution,
                                double** group_val );

protected:
    virtual int initialize();
    double calcPerformance_Max(double const &elev, double const &month, double const &forecast_diff) const;

private:
    double _initial_value;
    double _Rmin;
    double _initialVolume;
    int _isCopy;
    double _tableConv;
};

#endif