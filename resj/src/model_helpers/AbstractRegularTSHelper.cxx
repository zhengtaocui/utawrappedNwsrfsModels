/** File Name: AbstractRegularTSHelper.cxx
  * Author   : Zhengtao Cui
  * Created on : 12/31/2024
  * Description: Implementation of the regular timeseries helper abstract class
  */

#include <chrono>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include "resj_main.h"

#include "AbstractRegularTSHelper.h"

template< typename TSType >
std::chrono::system_clock::time_point
 AbstractRegularTSHelper< TSType >::int_to_time_point( int const& t ){
  std::string start_time = std::to_string( t );
  std::tm tm = {};
  std::istringstream iss(start_time);
  iss >> std::get_time(&tm, "%Y%m%d%H");
  std::chrono::system_clock::time_point tp;
  if (iss.fail()) {
      std::cerr << "Failed to parse time string\n";
  } else {
        // Convert the tm struct to a time_t
      std::time_t tt = std::mktime(&tm);

      // Convert the time_t to a system_clock::time_point
      tp = std::chrono::system_clock::from_time_t(tt);

      std::cout << "Parsed time_point: " << tp.time_since_epoch().count() << " seconds since epoch\n";
    }
  return tp;
}

/* default constructor
 */
template< typename TSType >
AbstractRegularTSHelper< TSType >::
AbstractRegularTSHelper(){ source = NULL;  }

template< typename TSType >
AbstractRegularTSHelper< TSType >::
AbstractRegularTSHelper( TSType* src ):source( src ){ }

template< typename TSType >
AbstractRegularTSHelper< TSType >::
AbstractRegularTSHelper( const AbstractRegularTSHelper< TSType >& src ){
     this->source = src.source;
}

template< typename TSType >
AbstractRegularTSHelper< TSType >::~AbstractRegularTSHelper(){ }

/** Set source
 */
template< typename TSType >
void AbstractRegularTSHelper< TSType >::setSource( TSType* src ){ 
	source = src; 
}

/** Get source
 */
template< typename TSType >
TSType* AbstractRegularTSHelper< TSType >::getSource() const { return source; }

template< typename TSType >
AbstractRegularTSHelper< TSType >& 
   AbstractRegularTSHelper< TSType >::operator=( 
		    AbstractRegularTSHelper< TSType > const& other )
{
        //swap( *this, other );
        this->source = other.source;	
        return *this;
}

template< typename TSType >
void swap( AbstractRegularTSHelper< TSType >& obj1, 
		AbstractRegularTSHelper< TSType >& obj2){
	std::swap( obj1.source, obj2.source);
}

template class AbstractRegularTSHelper< TimeSeries >;
