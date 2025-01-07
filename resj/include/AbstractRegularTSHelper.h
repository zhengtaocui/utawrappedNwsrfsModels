#ifndef AbstractRegularTSHelper_H
#define AbstractRegularTSHelper_H

/** File Name: AbstractRegularTSHelper.h
  * Author   : Zhengtao Cui
  * Created on : 12/31/24
  * Description: Declearation of the abstract regular timeseries helper class
  */

template< typename TSType >
class AbstractRegularTSHelper {

	public:
                /** default constructor
                 */
                AbstractRegularTSHelper(void);

                /** constructor
                 */
                AbstractRegularTSHelper(TSType* src );

                /** destructor
                 */
                virtual ~AbstractRegularTSHelper(void) = 0;

		 /** Set source
                 */
		void setSource( TSType* src);

                /** Get source 
                 */
                TSType* getSource() const;

        private:
		TSType* source;

}; //AbstractRegularTSHelper

#endif // AbstractRegularTSHelper_H
