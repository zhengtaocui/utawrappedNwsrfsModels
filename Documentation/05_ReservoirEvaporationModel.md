# Reservoir Evaporation and Area Modeling

## Current Implementation

### Overview
The RESJ system currently handles reservoir evaporation through the `RainEvap` class, which is implemented as a `ReservoirMethod`. This method calculates the impact of precipitation and evaporation on reservoir storage and water surface elevation, but does not directly use the reservoir surface area in its calculations.

### Process Flow
1. The `RainEvap::solveMethod` function is called during the reservoir solution process
2. Evaporation and precipitation data are retrieved from either:
   - Observed timeseries (`_evap_obs`, `_precip_obs`)
   - Control tables (`_evap_ctl`, `_precip_ctl`)
   - Default values (0 if data is missing)
3. Net elevation change is calculated: `elev_gain = (precip - evap) / 1000.0` (converting mm to m)
4. New pool elevation is determined: `new_pool = _owner->_pool + elev_gain`
5. Storage change is calculated using the elevation-storage relationship:
   ```cpp
   double oldStor = _owner->_elev_stor_tbl.lookup(_owner->_pool, GETCOLUMN_2, ALLOW_BOUNDS);
   double newStor = _owner->_elev_stor_tbl.lookup(new_pool, GETCOLUMN_2, ALLOW_BOUNDS); 
   loss = oldStor - newStor;
   ```
6. The reservoir's state is updated:
   ```cpp
   _owner->_loss = loss;
   _owner->_pool = new_pool;
   _owner->_storage = newStor;
   ```
7. Later, in `Reservoir::finalizeSolution`, the water balance is calculated without explicitly including evaporation losses, as they have already been accounted for in the updated storage value.

### Limitations
1. **Area-Independent Evaporation**: The current implementation applies evaporation as a direct change in elevation, regardless of the reservoir's surface area. This simplification may not accurately represent the physical process where evaporation volume is proportional to surface area.

2. **Seasonal Variation**: While the system has infrastructure for monthly evaporation rates (`_monthlyEvapRates[12]`), these do not appear to be actively used in the current implementation.

3. **Area Calculation**: The reservoir area is calculated from storage using the storage-area relationship (`_stor_area_tbl`), but this is primarily for output purposes and not used in evaporation calculations.

## Proposed Improvements

### Enhanced Evaporation Model

To better account for seasonal variations and the relationship between surface area and evaporation, the following improvements are recommended:

1. **Area-Based Evaporation Calculation**:
   ```
   evaporation_volume = evaporation_rate * reservoir_surface_area * timestep_duration
   ```
   where:
   - `evaporation_rate` is in depth per time (e.g., mm/day)
   - `reservoir_surface_area` is in square meters
   - `timestep_duration` is in appropriate time units (e.g., fraction of a day)

2. **Seasonal Evaporation Rates**:
   - Utilize the existing `_monthlyEvapRates` array to store monthly evaporation rates
   - Implement a method to interpolate between monthly values for smoother transitions
   - Allow for both observed data and seasonal patterns to be combined

3. **Dynamic Area Calculation**:
   - Use the storage-area relationship more actively in the water balance
   - Calculate average area over the timestep for more accurate evaporation volumes

### Implementation Approach

To preserve the current implementation while adding these improvements:

1. **Create an Enhanced RainEvap Method**:
   - Develop a new `EnhancedRainEvap` class that extends `RainEvap`
   - Implement area-based calculations while maintaining backward compatibility

2. **Modify the Calculation Process**:
   ```cpp
   // Get current area from storage
   double currentArea = _owner->getAreaFromStorage(_owner->_storage);
   
   // Get evaporation rate for current month (mm/day)
   int currentMonth = cur_date.getMonth() - 1; // 0-based index
   double evapRate = _monthlyEvapRates[currentMonth];
   
   // If observed data is available, use it instead or blend with seasonal pattern
   if (evap != MISSING) {
       evapRate = evap;
   }
   
   // Calculate evaporation volume (cubic meters)
   double timestepFraction = Method::getTimeStepSec() / 86400.0; // fraction of day
   double evapVolume = (evapRate / 1000.0) * currentArea * timestepFraction;
   
   // Calculate new storage
   double newStorage = _owner->_storage - evapVolume;
   
   // Calculate new pool elevation from storage
   double newPool = _owner->_elev_stor_tbl.lookup(newStorage, GETCOLUMN_1, ALLOW_BOUNDS);
   ```

3. **Data Requirements**:
   - Monthly evaporation rates for each reservoir (mm/day)
   - Storage-area tables for all reservoirs
   - Optional observed evaporation data when available

4. **Configuration Options**:
   - Allow switching between the original and enhanced methods
   - Provide blending options for when both observed and seasonal data are available

## Benefits of Enhanced Approach

1. **Physical Accuracy**: Better represents the physical process where evaporation is proportional to surface area.

2. **Seasonal Adaptability**: Accounts for seasonal variations in evaporation rates.

3. **Flexibility**: Works with or without observed evaporation data.

4. **Backward Compatibility**: Preserves the current implementation while offering improved accuracy.

5. **Water Balance Integrity**: Maintains proper accounting of water volumes throughout the reservoir system.

## Implementation Recommendations

1. Implement the enhanced evaporation model as a new class to maintain backward compatibility.

2. Add configuration options to control which evaporation model is used.

3. Develop a data preparation tool to generate monthly evaporation rates from historical data.

4. Ensure all reservoirs have proper storage-area relationships defined.

5. Add validation checks to compare the enhanced model against the current implementation.
