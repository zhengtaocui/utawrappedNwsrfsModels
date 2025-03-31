#ifndef WaterPump_INCLUDED
#define WaterPump_INCLUDED

#include "Component.h"
#include "HourTS.h"

// Pump operation modes
#define PUMP_MODE_CONTINUOUS  0  // Pump operates continuously
#define PUMP_MODE_SCHEDULED   1  // Pump operates on a schedule
#define PUMP_MODE_RULE_BASED  2  // Pump operates based on rules

// Pump status values
#define PUMP_STATUS_OFF       0  // Pump is off
#define PUMP_STATUS_ON        1  // Pump is on

class WaterPump : public Component {
public:
    WaterPump();                        // Default constructor
    WaterPump(const WaterPump&);        // Copy constructor
    virtual ~WaterPump();               // Destructor

    // Required Component virtual methods
    virtual WaterPump* copy();          // Create copy of this component
    virtual int finalizeSolution(TSDate&);
    virtual int freeDataSpace();
    virtual void printContents(FILE*);
    virtual int setStates(char**, int);
    virtual double* getInternalValuePtr(char*);
    virtual int solveMethod(TSDate&, int, double** = NULL);

    // WaterPump specific methods
    int construct(char**, int);        // Parse parameters from config
    bool isOperational(TSDate& currentDate) const;
    bool shouldPumpBeOn(TSDate& currentDate) const;
    void setPumpStatus(int status);

    // Water balance methods
    int setupWaterBalanceConnections();  // Set up special tie connections
    void updateWaterBalance(TSDate& date);  // Update water balance in source and destination

    // Accessor methods
    double getFlowRate() const;
    double getHeadLoss() const;
    double getPumpHead() const;
    int getPumpStatus() const;
    Component* getSource() const;
    Component* getDestination() const;

    // Setter methods
    void setSource(Component* source);
    void setDestination(Component* destination);

private:
    int initialize();          // Initialize data members

    // Physical properties
    double pumpEfficiency;     // Pump efficiency (0-1)
    double pipeLength;         // Length of pipe (m)
    double pipeDiameter;       // Diameter of pipe (m)
    double pipeRoughness;      // Pipe roughness coefficient
    double waterDensity;       // Water density (kg/m³)
    double gravity;            // Gravitational acceleration (m/s²)
    double flowRate;           // Current flow rate (m³/s)
    double headLoss;          // Head loss in pipe (m)
    double pumpHead;          // Total pump head (m)
    double heightDifference;  // Height difference between source and dest (m)
    double powerInput;        // Power input to pump (W)

    // Source and destination
    Component* _source;        // Source component (Node or Reservoir)
    Component* _destination;   // Destination component (Node or Reservoir)
    int _sourceType;           // 0 = Node, 1 = Reservoir
    int _destinationType;      // 0 = Node, 1 = Reservoir
    char _sourceID[MAXC];      // ID of source component
    char _destinationID[MAXC]; // ID of destination component

    // Operation parameters
    int _operationMode;        // 0 = continuous, 1 = scheduled, 2 = rule-based
    TSDate _startDate;         // Start date for scheduled operation
    TSDate _endDate;           // End date for scheduled operation
    int _pumpStatus;           // Current status (0 = off, 1 = on)

    // Rule-based operation parameters
    double _minSourceLevel;    // Minimum source level to operate
    double _maxDestLevel;      // Maximum destination level to operate
    double _minPowerAvailable; // Minimum power required to operate

    // Time series
    HourTS* _flow_ts;         // Flow time series
    HourTS* _power_ts;        // Power time series
    HourTS* _status_ts;       // Status time series

    // Special tie time series for water balance
    HourTS _source_withdraw_ts;  // Time series for water withdrawn from source
    HourTS _dest_inflow_ts;      // Time series for water delivered to destination

    // Helper methods
    double calculateReynoldsNumber(double flowVelocity, double waterViscosity) const;
    double calculateFrictionFactor(double reynoldsNumber) const;
    double calculateHeadLoss(double flowVelocity);
    double calculatePumpHead(double reservoirHeightDifference, double flowVelocity);
    double calculateFlowRate(double reservoirHeightDifference, double powerInput);

    // Helper methods for PumpOperation
    void setPowerInput(double power);
    double getPumpEfficiency() const { return pumpEfficiency; }
};

#endif