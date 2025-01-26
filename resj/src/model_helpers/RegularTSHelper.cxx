/** File Name: RegularTSHelper.h
  * Author   : Zhengtao Cui
  * Created on : 1/5/25
  * Description: Declearation of the  regular timeseries helper class
  */

#include <cstdlib>
#include <ctime>
#include <algorithm>
#include <iterator>
#include "resj_main.h"
#include "RegularTSHelper.h"

/* default constructor
 *
 */
template< typename TSType >
RegularTSHelper< TSType >::RegularTSHelper(void) { isOutput = 1;}

/** constructor
*/
template< typename TSType >
RegularTSHelper< TSType >::RegularTSHelper(TSType* src ):AbstractRegularTSHelper< TSType >( src ){ isOutput = 1;}

/** constructor
*/
template< typename TSType >
RegularTSHelper< TSType >::RegularTSHelper(char* id, char* type, int const& timestep, int count,
				                        float* DataArray, int offset, int isOutput ){
          this->isOutput = isOutput;
	  TSType* src = NULL;
	  if ( ! isOutput ) // 0 - output, 1 - input
	  {
             /* Allocate memory for each time series */
             src = (TimeSeries *)(calloc(1, sizeof(TimeSeries)));
             //src = new TimeSeries();

	     strcpy(src->units,"N/A");
	     strcpy(src->dimensions,"N/A");
	     strcpy(src->id,id);
	     strcpy(src->type,type);
	     src->count = count;
	     src->timeStep = timestep;

             /* Allocate memory for the values/dates in each time series */
             src->value = (float*)(calloc( src->count, sizeof(float)));
             //src->value = new float[ src->count ];
 
             /* Allocate memory for the values/dates in each time series */
             src->dateTime = (int*)(calloc((src->count), sizeof(int)));
             //src->dateTime = new int[ src->count ];

             int  julianHours = getJulianDayForStartOfRun() * 24 + 
                      getJulianHourForStartOfRun() + timestep; 
   
             if ( getFewsDebugFlag() > 0 )
             {
                  logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                  "total julianHours = %d, timeStep = %d, julianHourForStartOfRun = %d\n",
                  julianHours, timestep, getJulianHourForStartOfRun());
             }
   
             char dateString[DATESTRINGLENGTH];
             char currtimestring[DATESTRINGLENGTH+4+1];
             memset(dateString,'\0', DATESTRINGLENGTH);
             convertFromJulianHourToMMDDYYYYHHZ(julianHours,dateString);

	     strncpy( currtimestring,  dateString, DATESTRINGLENGTH );
	     strncpy( currtimestring + 10, "0000", 4 );
	     currtimestring[14]='\0';

	     setenv("TZ", "UTC", 1);
             tzset();

	     struct tm tm_start_time;
             //strptime(dateString, "%Y%m%d%H", &tm_start_time);
             strptime(currtimestring, "%Y%m%d%H%M%S", &tm_start_time);
             //time_t curr_time = mktime(&tm_start_time) - timezone;
             time_t curr_time = mktime(&tm_start_time);

             struct tm* timeinfo;
             for (int index = 0; index < src->count; ++index)
	     {
	        src->value[ index ] = DataArray[ offset + index ]; 

                timeinfo = gmtime(&curr_time);
                strftime(currtimestring, sizeof(currtimestring), 
				            "%Y%m%d%H", timeinfo);
                src->dateTime[ index ] = atoi( currtimestring );
                //julianHours += timestep;
		curr_time += timestep * 3600;
	     }
	  }
	  else
	  {
	     src = getOneTimeSeries( id, type, timestep, &count);
	  }
          this->setSource( src );
}

/** copy constructor
*/
template< typename TSType >
RegularTSHelper< TSType >::RegularTSHelper( 
		const RegularTSHelper< TSType >& other ){
          this->isOutput = other.getIsOutput();
	  TSType* src = NULL;
	  if ( ! this->isOutput ) // 0 - output, 1 - input
	  {
             /* Allocate memory for each time series */
             src = (TimeSeries *)(calloc(1, sizeof(TimeSeries)));
             //src = new TimeSeries();

	     strcpy(src->units,"N/A");
	     strcpy(src->dimensions,"N/A");
	     strcpy(src->id,other.getSource()->id);
	     strcpy(src->type,other.getSource()->type);
	     src->count = other.getSource()->count;
	     src->timeStep = other.getSource()->timeStep;

             /* Allocate memory for the values/dates in each time series */
             src->value = (float*)(calloc( src->count, sizeof(float)));
             //src->value = new float[ src->count ];
 
             /* Allocate memory for the values/dates in each time series */
             src->dateTime = (int*)(calloc((src->count), sizeof(int)));
             //src->dateTime = new int[ src->count ];

             int  julianHours = getJulianDayForStartOfRun() * 24 + 
                      getJulianHourForStartOfRun() + src->timeStep; 
   
             if ( getFewsDebugFlag() > 0 )
             {
                  logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                  "total julianHours = %d, timeStep = %d, julianHourForStartOfRun = %d\n",
                  julianHours, src->timeStep, getJulianHourForStartOfRun());
             }
   
             char dateString[DATESTRINGLENGTH];
             char currtimestring[DATESTRINGLENGTH+4+1];
             memset(dateString,'\0', DATESTRINGLENGTH);
             convertFromJulianHourToMMDDYYYYHHZ(julianHours,dateString);

	     strncpy( currtimestring,  dateString, DATESTRINGLENGTH );
	     strncpy( currtimestring + 10, "0000", 4 );
	     currtimestring[14]='\0';

	     setenv("TZ", "UTC", 1);
             tzset();

	     struct tm tm_start_time;
             //strptime(dateString, "%Y%m%d%H", &tm_start_time);
             strptime(currtimestring, "%Y%m%d%H%M%S", &tm_start_time);
             time_t curr_time = mktime(&tm_start_time);

             struct tm* timeinfo;
             for (int index = 0; index < src->count; ++index)
	     {
	        src->value[ index ] = other.getSource()->value[ index ]; 

                timeinfo = gmtime(&curr_time);
                strftime(currtimestring, sizeof(currtimestring),
			                       	"%Y%m%d%H", timeinfo);
                src->dateTime[ index ] = atoi( currtimestring );
		curr_time += src->timeStep * 3600;
	     }
	  }
	  else
	  {
	     src = other.getSource();
	  }
          this->setSource( src );

}


/** destructor
*/
template< typename TSType >
RegularTSHelper< TSType >::~RegularTSHelper(void){
	if ( ! isOutput )
	{
           //delete[] this->getSource()->value;
           //delete[] this->getSource()->dateTime;
	   //delete this->getSource(); 
           free( this->getSource()->value );
           free( this->getSource()->dateTime );
	   free( this->getSource() ); 
	   this->setSource(NULL);
	}
} 

template< typename TSType >
std::string RegularTSHelper< TSType >::getTSID() const {
     std::string id = std::string( this->getSource()->id );
     return id;
} 

template< typename TSType >
std::string RegularTSHelper< TSType >::getTSType() const {
     std::string type = this->getSource()->type;
     return type;
} 

template< typename TSType >
std::string RegularTSHelper< TSType >::getTSUnit() const {
     std::string unit = this->getSource()->units;
     return unit;
}

template< typename TSType >
std::string RegularTSHelper< TSType >::getTSDimension() const {
     std::string dim = this->getSource()->dimensions;
     return dim;
}

template< typename TSType >
int RegularTSHelper< TSType >::getTimeStepInHours() const {
     return this->getSource()->timeStep;
}

template< typename TSType >
int RegularTSHelper< TSType >::getIsOutput() const {
     return this->isOutput;
}

template< typename TSType >
float* RegularTSHelper< TSType >::getValuePtr() const {
     return this->getSource()->value;
}

template< typename TSType >
std::vector<float> RegularTSHelper< TSType >::getValueCopy() const {
     std::vector<float> values( this->getSource()->count );
     std::copy( this->getSource()->value, 
		this->getSource()->value + this->getSource()->count, 
		values.begin() );
     return values;
}
template< typename TSType >
std::chrono::system_clock::time_point
          RegularTSHelper< TSType >::getFirstValueTime() const {

     return AbstractRegularTSHelper< TSType >::int_to_time_point( 
		                          this->getSource()->dateTime[0] );
}

template< typename TSType >
std::chrono::system_clock::time_point
          RegularTSHelper< TSType >::getLastValueTime() const {

     return AbstractRegularTSHelper< TSType >::int_to_time_point( 
                   this->getSource()->dateTime[ this->getSource()->count ] );
}

template< typename TSType >
float RegularTSHelper< TSType >::min() const {
	auto it = std::min_element(this->getSource()->value, 
			this->getSource()->value + this->getSource()->count );
	return *it;
}

template< typename TSType >
RegularTSHelper< TSType >& RegularTSHelper< TSType >::operator=( 
		                      RegularTSHelper< TSType > other ){
     swap(*this, other);
     return *this;
}

template< typename TSType >
std::ostream& operator<< (std::ostream & os, const RegularTSHelper< TSType >& ts ){
     os << "Regular time series id : " << ts.getTSID() << std::endl;
     os << "Type : " << ts.getTSType() << std::endl;
     os << "Unit : " << ts.getTSUnit() << std::endl;
     os << "Dimensions : " << ts.getTSDimension() << std::endl;
     os << "Time step in hour(s) : " << ts.getTimeStepInHours() << std::endl;

     for( int i = 0; i < ts.getSource()->count; ++i )
     {
         os << ts.getSource()->value[ i ] << "     " << ts.getSource()->dateTime[ i ] << std::endl;
     }

     return os;
}


template< typename TSType >
void swap (RegularTSHelper< TSType >& obj1, RegularTSHelper< TSType >& obj2){
	std::swap( obj1.isOutput, obj2.isOutput );
//	swap( Abstractobj1.source, obj2.source );
        TSType* temp = obj2.getSource();
        obj2.setSource( obj1.getSource() );
        obj1.setSource( temp );
}

template< typename TSType >
RegularTSHelper< TSType > makeRegularTSHelper( char* id, char* type, 
		int timestep, int totalNumOfTimeSteps, 
		float* DataArray, int offset, int isOutput ) {

        RegularTSHelper< TSType > helper = RegularTSHelper< TSType > 
		(id, type, timestep, totalNumOfTimeSteps,
                                           DataArray, offset, isOutput );
	return helper;
}


template class RegularTSHelper< TimeSeries >;
template std::ostream& operator<< ( std::ostream &os, const RegularTSHelper < TimeSeries >&  ts);
template void swap( RegularTSHelper< TimeSeries >& obj1, RegularTSHelper< TimeSeries >& obj2);

template  RegularTSHelper< TimeSeries > makeRegularTSHelper< TimeSeries >(
                       char* id, char* type, 
		int timestep, int totalNumOfTimeSteps, 
		float* DataArray, int offset, int isOutput );
