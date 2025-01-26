#ifndef RegularTSHelper_H
#define RegularTSHelper_H

/** File Name: RegularTSHelper.h
  * Author   : Zhengtao Cui
  * Created on : 12/31/24
  * Description: Declearation of the  regular timeseries helper class
  */

#include <chrono>
#include <iostream>
#include <vector>
#include "AbstractRegularTSHelper.h"

template< typename TSType > class RegularTSHelper;

template< typename TSType >
std::ostream& operator<< ( std::ostream &os, const RegularTSHelper < TSType >&  ts);

template< typename TSType >
void swap(RegularTSHelper< TSType >& obj1,
			        RegularTSHelper< TSType >& obj2);

template< typename TSType >
RegularTSHelper< TSType > makeRegularTSHelper( char* id, char* type, 
		int timestep, int totalNumOfTimeSteps, 
		float* DataArray, int offset, int isOutput );

template< typename TSType >
class RegularTSHelper : public AbstractRegularTSHelper < TSType > {

	public:
                friend std::ostream& operator<< <> ( std::ostream &os, const RegularTSHelper < TSType >&  ts);

                friend void swap <> (RegularTSHelper< TSType >& obj1,
			        RegularTSHelper< TSType >& obj2);

                /** default constructor
                 */
                RegularTSHelper(void);

                /** constructor
                 */
                RegularTSHelper(TSType* src );

                /** constructor
                 */
                RegularTSHelper(char* id, char* type, int const& timestep, int count, 
				                        float* DataArray, int offset, int isOutput );

                /** copy constructor
                 */
                RegularTSHelper( const RegularTSHelper< TSType >& other );

                /** destructor
                 */
                virtual ~RegularTSHelper(void) override; 

                std::string getTSID() const;
                std::string getTSType() const;
                std::string getTSUnit() const;
                std::string getTSDimension() const;
		int getTimeStepInHours() const;
		int getIsOutput() const;
		float* getValuePtr() const;
		std::vector<float> getValueCopy() const;

                std::chrono::system_clock::time_point getFirstValueTime() const;

	        std::chrono::system_clock::time_point getLastValueTime() const;

		RegularTSHelper& operator=( 
				RegularTSHelper< TSType > other );

		float min() const;

        private:
		int isOutput; //0 - output, 1 - input


}; //RegularTSHelper


#endif // RegularTSHelper_H
