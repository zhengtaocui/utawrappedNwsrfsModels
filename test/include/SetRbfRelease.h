#ifndef SET_RBF_RELEASE_H
#define SET_RBF_RELEASE_H

#include "Reservoir.h"
#include <vector>
#include <cmath>
#include <cstring>

struct RBFParams {
    double R;    // Maximum release
    double t0;   // Time center
    double tr;   // Time spread
    double l0;   // Level center
    double lr;   // Level spread
};

class SetRbfRelease {
public:
    SetRbfRelease(Reservoir* owner) 
        : _owner(owner), _Rmin(0.0), _initialVolume(MISSING), _Active(1) {}
    
    SetRbfRelease(const SetRbfRelease& other, Reservoir* new_owner) 
        : _owner(new_owner), _table(other._table), _Rmin(other._Rmin),
          _initialVolume(other._initialVolume), _Active(other._Active) {
        _isCopy = 1;
    }

    const char* getType() const { return "SETRBFREL"; }
    
    double RBFRelease(double elev, double month) const {
        double release = 0.0;
        for (const auto& param : _table) {
            double timeEffect = gaussian(month, param.t0, param.tr);
            double levelEffect = gaussian(elev, param.l0, param.lr);
            release += param.R * timeEffect * levelEffect;
        }
        return release;
    }

    void setInactiveState() {
        _Rmin = 0.0;
        _initialVolume = MISSING;
        _Active = 0;
    }

    int buildTable(char** data, int numRows) {
        for (int i = 0; i < numRows; i++) {
            RBFParams params;
            sscanf(data[i], "%lf %lf %lf %lf %lf", 
                   &params.R, &params.t0, &params.tr, &params.l0, &params.lr);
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
    std::vector<RBFParams> _table;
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

#endif // SET_RBF_RELEASE_H