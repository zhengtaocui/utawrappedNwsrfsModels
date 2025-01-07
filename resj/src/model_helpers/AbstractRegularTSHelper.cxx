/** File Name: AbstractRegularTSHelper.cxx
  * Author   : Zhengtao Cui
  * Created on : 12/31/2024
  * Description: Implementation of the regular timeseries helper abstract class
  */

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

template class AbstractRegularTSHelper< TimeSeries >;
