#ifndef RESERVOIR_H
#define RESERVOIR_H

class Reservoir {
public:
    virtual ~Reservoir() = default;
    virtual void initialize() = 0;
    virtual double getPool() const = 0;
    virtual double getStorage() const = 0;
    virtual double getRelease() const = 0;
    virtual double getWithdrawal() const = 0;
    virtual double getMinPool() const = 0;
    virtual void setPool(double value) = 0;
    virtual void setStorage(double value) = 0;
    virtual void setRelease(double value) = 0;
    virtual void setWithdrawal(double value) = 0;
    virtual double lookupElevationFromStorage(double storage) const = 0;
    virtual double lookupStorageFromElevation(double elevation) const = 0;

    // Made public for testing purposes
    double _min_release = 0.0;
};

#endif // RESERVOIR_H