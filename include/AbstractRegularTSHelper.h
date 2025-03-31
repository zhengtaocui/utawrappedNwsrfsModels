#ifndef AbstractRegularTSHelper_H
#define AbstractRegularTSHelper_H

/** File Name: AbstractRegularTSHelper.h
  * Author   : Zhengtao Cui
  * Created on : 12/31/24
  * Description: Declearation of the abstract regular timeseries helper class
  */

#include <chrono>

template< typename TSType > class AbstractRegularTSHelper;

template< typename TSType >
void swap(AbstractRegularTSHelper< TSType >& obj1,
			        AbstractRegularTSHelper< TSType >& obj2);

template< typename TSType >
class AbstractRegularTSHelper {

	public:

                friend void swap <> (AbstractRegularTSHelper< TSType >& obj1,
			        AbstractRegularTSHelper< TSType >& obj2);

		static std::chrono::system_clock::time_point
			int_to_time_point( int const& t );

                /** default constructor
                 */
                AbstractRegularTSHelper(void);

                /** constructor
                 */
                AbstractRegularTSHelper(TSType* src );

                /** copy constructor
                 */
                AbstractRegularTSHelper(
			const AbstractRegularTSHelper< TSType >& other );

                /** destructor
                 */
                virtual ~AbstractRegularTSHelper(void) = 0;

		 /** Set source
                 */
		void setSource( TSType* src);

                /** Get source 
                 */
                TSType* getSource() const;

		AbstractRegularTSHelper& operator=( AbstractRegularTSHelper< TSType > const& other );
        private:
		TSType* source;

}; //AbstractRegularTSHelper

#endif // AbstractRegularTSHelper_H
