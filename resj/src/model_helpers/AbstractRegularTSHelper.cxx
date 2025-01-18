/** File Name: AbstractRegularTSHelper.cxx
  * Author   : Zhengtao Cui
  * Created on : 12/31/2024
  * Description: Implementation of the regular timeseries helper abstract class
  */

#include <algorithm>
#include "resj_main.h"

#include "AbstractRegularTSHelper.h"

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
