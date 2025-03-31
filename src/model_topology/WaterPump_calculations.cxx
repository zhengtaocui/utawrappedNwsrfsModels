#include "WaterPump.h"
#include "resj_main.h"
#include <cmath>

double WaterPump::calculateReynoldsNumber(double flowVelocity, double waterViscosity) const {
    return (flowVelocity * pipeDiameter) / waterViscosity;
}

double WaterPump::calculateFrictionFactor(double reynoldsNumber) const {
    // Swamee-Jain approximation of Colebrook-White equation
    double relativeRoughness = pipeRoughness / pipeDiameter;
    return 0.25 / pow(log10(relativeRoughness/3.7 + 5.74/pow(reynoldsNumber, 0.9)), 2);
}

double WaterPump::calculateHeadLoss(double flowVelocity) {
    // Use Darcy-Weisbach equation
    double waterViscosity = 1.0e-6; // Dynamic viscosity of water at 20°C
    double reynoldsNumber = calculateReynoldsNumber(flowVelocity, waterViscosity);
    double frictionFactor = calculateFrictionFactor(reynoldsNumber);
    
    headLoss = frictionFactor * (pipeLength/pipeDiameter) * 
               (flowVelocity*flowVelocity)/(2*gravity);
    return headLoss;
}

double WaterPump::calculatePumpHead(double reservoirHeightDifference, double flowVelocity) {
    // Total head = static head + dynamic head losses
    double headLoss = calculateHeadLoss(flowVelocity);
    pumpHead = reservoirHeightDifference + headLoss;
    return pumpHead;
}

double WaterPump::calculateFlowRate(double reservoirHeightDifference, double powerInput) {
    // Use iterative method to find flow rate
    const int maxIterations = 100;
    const double tolerance = 1e-6;
    double flowGuess = 0.1; // Initial guess
    
    for(int i = 0; i < maxIterations; i++) {
        // Calculate flow velocity
        double flowArea = M_PI * pow(pipeDiameter/2, 2);
        double velocity = flowGuess / flowArea;
        
        // Calculate required head
        double head = calculatePumpHead(reservoirHeightDifference, velocity);
        
        // Calculate flow rate from power equation
        // P = ρgQH/η where:
        // P = power input
        // ρ = water density
        // g = gravity
        // Q = flow rate
        // H = total head
        // η = pump efficiency
        double newFlowRate = (powerInput * pumpEfficiency) / 
                           (waterDensity * gravity * head);
        
        // Check convergence
        if(fabs(newFlowRate - flowGuess) < tolerance) {
            flowRate = newFlowRate;
            return flowRate;
        }
        
        // Update guess with damping to improve convergence
        flowGuess = 0.5 * (flowGuess + newFlowRate);
    }
    
    // If we didn't converge, return best estimate
    flowRate = flowGuess;
    return flowRate;
}