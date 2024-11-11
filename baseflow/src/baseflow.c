/******************************************************************************
   Filename: baseflow.c

   Description:
   ============
      1. Use the arguments file passed in from fews
      2. Reads time series from ts.txt file
      3. Reads parameters from params.txt
      4. Checks if the params are changed. If so read the params_saved.txt file
         and call the cox38 routine to get the carry over. Else read the
         carry over states from statesI.txt file
      5. Executes the BASEFLOW operation - #38
      6. Saves output carryover states.
      7. Writes output time series.

   Inputs:

   Outputs:

   Change History
   ==============
   DATE          VERSION    PROGRAMMERS          NOTES
   ----------    -------    -----------------    ----------------------
   May 2009      1          Varalakshmi Rajaram  Initial Implementation
   07/22/10      2          Varalakshmi/Cham     Fixed memory leak
******************************************************************************/

#include "baseflow.h"

int main(int argc, char **argv)
{
   clock_t start, end;
   double cpu_time_used;
   
   float pCurrent[1000], cCurrent[2];
   float pPrevious[1000], cPrevious[2];

   /* declaration for variable that hold input time series 
      from input ts file */

   /* Baseflow Recession data mentioned in ts.txt 
    * If input is given then it will be acting as both input and output
    */
   float *baseflowRecessionTsData = NULL;

   int doCox = 0;
   /* default 0 means don't read states file*/
   int carrayReadFlag = 0; 

   start = clock();
   
   if( readOptions(argc, argv) < 0 )
   {
      exit(0);
   }

   setInformationFromArguments(argv[1]);

   char *diagFileName = getDiagFileName();
   logMessageWithArgsAndExitOnError(DEBUG_LEVEL,  
                   "diagFileName = %s",diagFileName );

   memset(pCurrent, 0, sizeof(pCurrent));
   memset(cCurrent, 0, sizeof(cCurrent));
   memset(pPrevious, 0, sizeof(pPrevious));
   memset(cPrevious, 0, sizeof(cPrevious));

   char paramsFileName[FILE_NAME_LENGTH];
   memset(paramsFileName, 0, sizeof(FILE_NAME_LENGTH));
   strcpy(paramsFileName, getParamFileName());

   /* read the parameters from seg-def file */
   pin38_(pCurrent, cCurrent, getParamFileName());

   logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                      "After pin read from[%s]\n", paramsFileName);

   char prevParamsInfo[FILE_NAME_LENGTH];
   memset(prevParamsInfo, 0, sizeof(FILE_NAME_LENGTH));
   strcpy(prevParamsInfo, getPrevParamsInfo());
   if (strcmp(prevParamsInfo, "PARAMS_UNCHANGED"))
   {
      logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                                    "Params changed ...");
      doCox = 1;

      /* read params_saved.txt */
      pin38_(pPrevious, cPrevious, prevParamsInfo);
    
      /* memset cCurrent since the actual states are read from 
         statesI.txt unlike the pin routine filling the values 
         from the params file */
      memset(cPrevious, 0, sizeof(cPrevious));

      /* read states which actually matches the old params */
      readStates(pPrevious, cPrevious);

      logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                       "After carray read from statesI.txt");

      cox38_(pPrevious, cPrevious, pCurrent, cCurrent);

      logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                       "Carry over transfer is done");
   }

   if (doCox == 0)
   {
      /* memset cCurrent since the actual states are read from 
         statesI.txt unlike the pin routine filling the values 
         from the params file */
      memset(cCurrent, 0, sizeof(cCurrent));

      /* read states which actually matches the params.txt */
      readStates(pCurrent, cCurrent);
   }
  
   int outputTimeSeriesFlag = getIntegerFromPArray(pCurrent, 9);

   int resolutionForBaseFlow;

   /** If this flag is set to 2 then we have to read the input 
       time series else, there is no input time series */
   if(outputTimeSeriesFlag == 2)
   {
      /* load the time series first */
      readAllInputTimeSeries();
      
      resolutionForBaseFlow = 24;

      getRequiredInputTimeSeries(pCurrent, resolutionForBaseFlow, 
                                 &baseflowRecessionTsData);
   }

   /* Baseflow data- one of the outputs - this is optional output, 
      and is based on the seg defn*/

   int resolutionForBaseFlowOutput = getIntegerFromPArray(pCurrent, 6);

   struct ModelArgs modelArgs = getModelArgs();
   if (modelArgs.baseflowModelTimeInterval != resolutionForBaseFlowOutput)
   {
       logMessageWithArgsAndExitOnError(FATAL_LEVEL, 
        "Exiting since model time interval in properties [%d] \
         and in params file [%d] are different",
         modelArgs.baseflowModelTimeInterval, resolutionForBaseFlowOutput);
   }
   else
   {
       logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
        "model time interval in properties [%d] \
         and in params file [%d] are same",
         modelArgs.baseflowModelTimeInterval, resolutionForBaseFlowOutput);
   }

   int countOfBaseFlowOuputTimeSeries = getNumberOfElementsInTimeSeries(
                                               resolutionForBaseFlowOutput);

   float *baseflowTsData = (float*) calloc(countOfBaseFlowOuputTimeSeries+1,						sizeof(float)); 

   /* call ex routine thereby execute the model */
   ex38_(pCurrent, cCurrent, baseflowRecessionTsData, baseflowTsData);

   /* write output time series */
   char *outputTsFileName = getOutputTsFileName();
   FILE *outputTsFilePtr = fopen(outputTsFileName, "w");
  
   if(outputTsFilePtr == NULL)
   {
      logMessageWithArgsAndExitOnError( FATAL_LEVEL,
            "ERROR: Could not open [%s]\n", getOutputTsFileName() );
   }

   char *baseflowTimeSeriesId = getTimeSeriesIdFromPArray(pCurrent, 3);
   char *baseflowTimeSeriesDataTypeCode = 
                            getTimeSeriesCodeFromPArray(pCurrent, 5);

   writeOneTimeSeries(outputTsFilePtr, baseflowTimeSeriesId,
                        baseflowTimeSeriesDataTypeCode, 
                        resolutionForBaseFlowOutput,
                        baseflowTsData, countOfBaseFlowOuputTimeSeries);

   logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
             "Baseflow TimeSeries Id is [%s]", 
              baseflowTimeSeriesId);
   logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
              "Baseflow TimeSeries  Data Type Code is [%s]",
               baseflowTimeSeriesDataTypeCode);

   /** if this flag is 2 then write the output for baseflow recession also */
   if(outputTimeSeriesFlag == 2)
   {
      char *baseflowRecessionTimeSeriesId = getTimeSeriesIdFromPArray(
                                                          pCurrent, 18);
      char *baseflowRecessionTimeSeriesDataTypeCode = 
                   getTimeSeriesCodeFromPArray(pCurrent, 20);

      int countOfBaseFlowRecessionOuputTimeSeries = 
                   getNumberOfElementsInTimeSeries(resolutionForBaseFlow);
   
      writeOneTimeSeries(outputTsFilePtr, baseflowRecessionTimeSeriesId,
               baseflowRecessionTimeSeriesDataTypeCode, resolutionForBaseFlow,
               baseflowRecessionTsData, countOfBaseFlowRecessionOuputTimeSeries);
   }

   
   /* Free memory and close file for time series*/
   if(baseflowTsData != NULL)
      free(baseflowTsData);

   freeTimeSeries();

   fclose(outputTsFilePtr);

   /* Write state values to file */
   writeStates(pCurrent, cCurrent);

   freeStates();

   /* Compute CPU time for model run */
   end = clock();
   cpu_time_used = ((double) (end - start)) / CLOCKS_PER_SEC;
   logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
       "===> TOTAL RUN TIME FORTRAN MODEL: %.2f (seconds)", cpu_time_used );
      
   logMessage(DEBUG_LEVEL,"Exiting baseflow");

   closeDiagFile();

   return(SUCCESS);

}

/*****************************************************************
Module :
        getRequiredInputTimeSeries()
Input  :
        float * pArray - pArray populated by the pin routine.
        int resolution - driver resolution
        float **baseflowRecessionTsData - recession data

Description :
        Read the pArray info and populates the 
        recession data
******************************************************************/

void getRequiredInputTimeSeries(float *pArray, int resolution, 
                                float **baseflowRecessionTsData)
{
   int  count = getNumberOfElementsInTimeSeries(resolution);
   logMessageWithArgsAndExitOnError(DEBUG_LEVEL,  
                  "count for base flow recession timeseries= %d",count );

   TimeSeries *ts = NULL;

   /* get baseflow recession time series */
   char *baseflowRecessionTimeSeriesId = getTimeSeriesIdFromPArray(pArray, 18);
   char *baseflowRecessionTimeSeriesDataTypeCode = 
                  getTimeSeriesCodeFromPArray(pArray, 20);

   if(baseflowRecessionTimeSeriesId == NULL)
   {
     logMessage(FATAL_LEVEL, "ERROR: Baseflow Recession TimeSeries Id is NULL");
   }
   if(baseflowRecessionTimeSeriesDataTypeCode == NULL)
   {
     logMessage(FATAL_LEVEL, 
                 "ERROR: Baseflow Recession TimeSeries Data Type Code is NULL");
   }

   logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
       "Baseflow Recession TimeSeries Id is [%s]", 
        baseflowRecessionTimeSeriesId);
   logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
       "Baseflow Recession TimeSeries  Data Type Code is [%s]",
        baseflowRecessionTimeSeriesDataTypeCode);

   // read instantaeous discharge time series data
   ts = getOneTimeSeries(baseflowRecessionTimeSeriesId, 
                         baseflowRecessionTimeSeriesDataTypeCode,
                         resolution, &count);

   *baseflowRecessionTsData = ts->value;
}


/**********************************************************
Module: readStates()

Description : reads statesI.txt and filles the cArray

input : float *pArray

output: float *cArray

Change History: 
Date    Version Programmers         Notes
-----   ------- -----------         -----
May  2009 1     Varalakshmi Rajaram Initial implementation
************************************************************/

void readStates(float* pArray, float *cArray)
{

   /*If the flag is assigned a value of 1 at this stage then
    *read the states file for carry over
    */
   int carrayReadFlag = getIntegerFromPArray(pArray, 9);

   int indexOfCArray = 1;

   if(carrayReadFlag != 0)
   {
       /* read states file & populate  carray */
       int numOfStatesKeys, numOfStateUnits;
       float returnStateValue;
      
       readStatesFromFile(&numOfStatesKeys, &numOfStateUnits);

       if(carrayReadFlag ==1)
       {
           /* index of carray is 0 since carray has only one value in 
            * this case
            */
            returnStateValue = populateFloatStateValue(
                      "PREVIOUS_BASEFLOW", cArray,indexOfCArray);

            logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                      "PREVIOUS_BASEFLOW = [%f]", returnStateValue);

       }
       else // carrayReadFlag will be 2 
       {
           /* index of carray is 0 first and 1 next since carray 
            * has two value in this case
            */

            returnStateValue = populateFloatStateValue(
                     "PREVIOUS_BASEFLOW", cArray,indexOfCArray);

            logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                     "PREVIOUS_BASEFLOW = [%f]", returnStateValue);

            returnStateValue = populateFloatStateValue(
                     "PREVIOUS_RECESSION_COEFFICIENT", 
                       cArray,++indexOfCArray);

            logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                     "PREVIOUS_RECESSION_COEFFICIENT = [%f]", 
                      returnStateValue);

       }
   }
}


/**********************************************************
Module: writeStates()

Description : read the cArrayy write statesO.txt 

input : float *pArray
        float *cArray

Change History: 
Date    Version Programmers         Notes
-----   ------- -----------         -----
May  2009 1     Varalakshmi Rajaram Initial implementation
************************************************************/
void writeStates(float* pArray, float *cArray)
{
   /*If the flag is assigned a value of 1 at this stage then
    *read the states file for carry over
    */
   int carrayReadFlag = getIntegerFromPArray(pArray, 9);

   /* write output states */
   FILE *outputStateFilePtr = fopen(getOutputStateFileName(), "w+");

   if(outputStateFilePtr == NULL)
   {
      logMessageWithArgsAndExitOnError( FATAL_LEVEL,
            "ERROR: Could not open [%s]\n", getOutputStateFileName() );
   }

   int indexOfCArray = 1;

   if(carrayReadFlag != 0) // no output states if 0
   {
       writeStringStateToFile(outputStateFilePtr, "UNIT", "METRIC");

       if(carrayReadFlag ==1)
       {
           /* index of carray is 0 since carray has only one value in
            * this case
            */
            writeFloatStateToFile(outputStateFilePtr, 
                    "PREVIOUS_BASEFLOW",cArray, indexOfCArray);

       }
       else // carrayReadFlag will be 2
       {
           /* index of carray is 0 first and 1 next since carray
            * has two value in this case
            */
            writeFloatStateToFile(outputStateFilePtr, 
                    "PREVIOUS_BASEFLOW", cArray, indexOfCArray);
            writeFloatStateToFile(outputStateFilePtr, 
                    "PREVIOUS_RECESSION_COEFFICIENT", cArray, ++indexOfCArray);

       }
   }

  fclose(outputStateFilePtr);
}
