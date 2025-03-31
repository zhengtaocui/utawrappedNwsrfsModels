#ifndef SET_FIRO_RBF_RELEASE_H
#define SET_FIRO_RBF_RELEASE_H

#include "Reservoir.h"
#include "HourTS.h"
#include <vector>
#include <cmath>
#include <cstring>

struct FiroRBFParams {
    double R;     // Maximum release
    double t00;   // Time center
    double tr0;   // Time spread
    double l00;   // Level center
    double lr0;   // Level spread
    double t01;   // Time center
    double tr1;   // Time spread
    double l01;   // Level center
    double lr1;   // Level spread
    double t02;   // Time center
    double tr2;   // Time spread
    double l02;   // Level center
    double lr2;   // Level spread
};

class SetFiroRbfRelease {
public:
    SetFiroRbfRelease(Reservoir* owner) 
        : _owner(owner), _Rmin(0.0), _initialVolume(MISSING), _Active(1) {}
    
    SetFiroRbfRelease(const SetFiroRbfRelease& other, Reservoir* new_owner) 
        : _owner(new_owner), _table(other._table), _Rmin(other._Rmin),
          _initialVolume(other._initialVolume), _Active(other._Active) {
        _isCopy = 1;
    }

    const char* getType() const { return "SETFIRORBFREL"; }
    
    double RBFRelease(double elev, double month) const {
        double release = 0.0;
        for (const auto& param : _table) {
            double timeEffect = gaussian(month, param.t00, param.tr0);
            double levelEffect = gaussian(elev, param.l00, param.lr0);
            release += param.R * timeEffect * levelEffect;
        }
        return release;
    }

    void setInactiveState() {
        _Rmin = 0.0;
        _initialVolume = MISSING;
        _Active = 0;
    }

    int solveMethod(const TSDate& date, int flag, void*) {
        if (!_Active) return STATUS_SUCCESS;
        
        double elev = _owner->_prevPool;
        double month = static_cast<double>(date.toTm().tm_mon) / 11.0;
        
        double release = RBFRelease(elev, month);
        release = std::max(release, _owner->_min_release);
        
        _owner->setRelease(release);
        return STATUS_SUCCESS;
    }

    int buildTable(char** data, int numRows) {
        for (int i = 0; i < numRows; i++) {
            FiroRBFParams params;
            sscanf(data[i], "%lf %lf %lf %lf %lf", 
                   &params.R, &params.t00, &params.tr0, &params.l00, &params.lr0);
            params.R *= _tableConv;
            _table.push_back(params);
        }
        return STATUS_SUCCESS;
    }

    int transferCO(void*, char* old_co, char* new_co) {
        memcpy(new_co + 32, old_co + 32, 16);  // _Rmin
        memcpy(new_co + 48, old_co + 48, 16);  // _initialVolume
        return STATUS_SUCCESS;
    }

    int setCOstring() { return STATUS_SUCCESS; }
    int freeDataSpace() { return STATUS_SUCCESS; }

    // Public for testing
    int _group_id = RELEASE_METHOD;
    int _hasStates = 1;
    int _isCopy = 0;
    int _mode = NORMAL;
    double _initialVolume;
    double _Rmin;
    std::vector<FiroRBFParams> _table;
    int _Active;
    static constexpr double _tableConv = 1.0;

protected:
    Reservoir* _owner;

private:
    double gaussian(double x, double center, double spread) const {
        double dx = (x - center) / spread;
        return exp(-dx * dx);
    }
    
    static constexpr int RELEASE_METHOD = 1;
    static constexpr int NORMAL = 0;
    static constexpr double MISSING = -999.0;
    static constexpr int STATUS_SUCCESS = 0;
};

#endif // SET_FIRO_RBF_RELEASE_H