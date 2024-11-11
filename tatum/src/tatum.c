
/******************************************************************************
   Filename: tatum.c

   Description:
   ============
      1. Use the arguments file passed in from fews
      2. Reads time series from ts.txt file
      3. Reads parameters from params.txt
      4. Checks if the params are changed. If so read the params_saved.txt file
         and call the cox13 routine to get the carry over. Else read the
         carry over states from statesI.txt file
      5. Executes the TATUM operation - #13
      6. Saves output carryover states.
      7. Writes output time series.

   Inputs:

   Outputs:

   Change History
   ==============
   DATE          VERSION   PROGRAMMERS             NOTES
   ----------    -------   -----------------       ----------------------
                 1         Lee/Freddy/Varalakshmi  Initial Implementation
   07/22/10      2         Varalakshmi/Cham        Fixed memory leak		 
******************************************************************************/

#include "tatum.h"

int main(int argc, char **argv)
{

        clock_t start, end;
        double cpu_time_used;
	
	int driverResolution;
	
	float pCurrent[2000], cCurrent[2000];
	float pPrevious[2000], cPrevious[2000];
	float *workArray = NULL;
        int doCox = 0;

        /** inflow data from ts.txt **/
	float **inflowTsData = (float **)malloc(sizeof(float *));
	*inflowTsData = NULL;

        /** outflow data from model output**/
	float *outputData = NULL;
	//float *outputData = (float *)(malloc(sizeof(float)*20000));
	
	int nStates, stateUnits;
	int numberLayers;
	int numberCoefficients;
	int indexOfCarray;
	int i, wkSize;
	
        start = clock();
	
	if( readOptions(argc, argv) < 0 )
        {
           exit(0);
        }

        setInformationFromArguments(argv[1]);

	memset(pCurrent, 0, sizeof(pCurrent));
	memset(cCurrent, 0, sizeof(cCurrent));
	memset(pPrevious, 0, sizeof(pPrevious));
	memset(cPrevious, 0, sizeof(cPrevious));
	//memset(workArray, 0, sizeof(workArray));

        /*load the time series first */
        readAllInputTimeSeries();

        char paramsFileName[FILE_NAME_LENGTH];
        memset(paramsFileName, 0, sizeof(FILE_NAME_LENGTH));
        strcpy(paramsFileName, getParamFileName());

        /* read params.txt */
	pin13_(pCurrent, cCurrent, &wkSize, paramsFileName);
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
           pin13_(pPrevious, cPrevious, &wkSize, prevParamsInfo);
           logMessageWithArgsAndExitOnError(DEBUG_LEVEL, 
                         "After pin read from [%s]\n",
                          prevParamsInfo);

           /* memset cCurrent since the actual states are read from 
           statesI.txt unlike the pin routine filling the
           values from the params file */
           memset(cCurrent, 0, sizeof(cCurrent));

           /* read states which actually matches the old params */
           readStates(pPrevious, cPrevious);

           logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
               "After carray read from statesI.txt");

           cox13_(pPrevious, cPrevious, pCurrent, cCurrent);

           logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
                       "Carry over transfer is done");

        }
        if (doCox == 0)
        {
           /* memset cCurrent since the actual states are 
              read from statesI.txt unlike the pin routine filling 
              the values from the params file */
           memset(cCurrent, 0, sizeof(cCurrent));

           /* read states which actually matches the params.txt */
           readStates(pCurrent, cCurrent);
        }

	getRequiredInputTimeSeries(pCurrent, inflowTsData);
        //printf("wkSize: %d\n",wkSize);

        workArray = (float *) calloc(wkSize+1, sizeof(float));	
        outputData = (float*) calloc(outputCount, sizeof(float));
	ex13_(pCurrent,cCurrent,*inflowTsData,outputData, workArray);
	
	/* write output time series */
        char *outputTsFileName = getOutputTsFileName();
        FILE *outputTsFilePtr = fopen(outputTsFileName, "w");

	char *outputId = getTimeSeriesIdFromPArray(pCurrent, 11);	
	char *outputType = getTimeSeriesCodeFromPArray(pCurrent,13);
	driverResolution = getIntegerFromPArray(pCurrent,14);			
	 
	writeOneTimeSeries(outputTsFilePtr,outputId,outputType,
                  driverResolution,outputData,outputCount);

	writeStates(pCurrent, cCurrent);
	
        if (workArray != NULL)
	   free(workArray);

	if(inflowTsData != NULL)
	   free(inflowTsData);

	if(outputData != NULL)
	   free(outputData);

        fclose(outputTsFilePtr);

	freeTimeSeries();

	freeStates();


	/* Compute CPU time for model run */
        end = clock();
        cpu_time_used = ((double) (end - start)) / CLOCKS_PER_SEC;

        logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
          "===> TOTAL RUN TIME FORTRAN MODEL: %.2f (seconds)", 
          cpu_time_used );
	
	logMessage(DEBUG_LEVEL,"Exiting Tatum");

	closeDiagFile();

	return SUCCESS;	

}

/********************************************************************************
Module :
        getRequiredInputTimeSeries()
Input  :
        float * pArray - pArray populated by the pin routine.
        float **inflowTsData - inflow data

Description :
        Read the pArray info and populates the 
        inflow data
*******************************************************************************/

void getRequiredInputTimeSeries(float *pArray, float **inflowTsData)
{
	
	char *inflowTsId = NULL;
	char *inflowTsDataTypeCode = NULL;

	int resolution;
	int count;
	TimeSeries *tatumTs = NULL;

	//This TS is the driver for this model
	// Inflow time series identifier
	inflowTsId = getTimeSeriesIdFromPArray(pArray, 7);
	// Inflow time series data type
	inflowTsDataTypeCode = getTimeSeriesCodeFromPArray(pArray, 9);
	// inflow time series data interval (units of HR)
	resolution = getIntegerFromPArray(pArray, 10);

	//this is the end and start hour of the driver time series
	int tempStartDay, tempStartHour, tempEndDay, tempEndHour;

	count = getNumberOfElementsInTimeSeries(resolution);
	
	outputCount = count;

	tatumTs = getOneTimeSeries(inflowTsId, inflowTsDataTypeCode, 
                       resolution, &count);
	*inflowTsData = tatumTs->value;
}


/*******************************************************************************
Module: readStates()

Description : reads statesI.txt and filles the cArray

input : float *pArray

output: float *cArray

Change History:
Date    Version Programmers         Notes
-----   ------- -----------         -----
                Varalakshmi Rajaram 
******************************************************************************/

void readStates(float* pArray, float *cArray)
{
   int numberLayers = getIntegerFromPArray(pArray, 16); 
	
   //initialize index of cCurrent to 1
   int indexOfCarray = 1;
   int i;

   int numOfStatesKeys, numOfStateUnits;

   int stateFileReadFlag = 0;

   if(numberLayers > 0)
   {
	
   for(i = numberLayers; i > 0; i--) 
   { 
       int numberCoefficients = 
           getIntegerFromPArray(pArray, 17 + (numberLayers -i)); 


       if(numberCoefficients > 1) 
       {   	   
	      
          if(stateFileReadFlag == 0)
          {
            readStatesFromFile(&numOfStatesKeys, &numOfStateUnits);
            stateFileReadFlag = 1;
          }
	  char stateKey[14] = {'\0'};
	  sprintf(stateKey,"LAYER%d_FLOW",i);

	  populateArrayOfFloatStateValues(stateKey,
                numberCoefficients-1, cArray, indexOfCarray);

	  indexOfCarray = indexOfCarray + numberCoefficients-1;
        }
   }
   }
}



/******************************************************************************
Module: writeStates()

Description : read the cArrayy write statesO.txt 

input : float *pArray
        float *cArray

Change History:
Date    Version Programmers         Notes
-----   ------- -----------         -----
                Varalakshmi Rajaram 
*******************************************************************************/
void writeStates(float* pArray, float *cArray)
{

    FILE *outputStateFilePtr = fopen(getOutputStateFileName(), "w+");
	
    int indexOfCarray = 1;
    int i;
    int numberLayers = getIntegerFromPArray(pArray, 16); 
	
    writeStringStateToFile(outputStateFilePtr, "UNIT", "METRIC");

    for(i = numberLayers; i > 0; i--) 
    { 
        int numberCoefficients = getIntegerFromPArray(pArray, 
                                     17 + (numberLayers -i)); 

        if (numberCoefficients > 1) 
	{   	   
	   char stateKey[14];
	   sprintf(stateKey,"LAYER%d_FLOW",i);
	   writeArrayOfFloatStatesToFile(outputStateFilePtr, stateKey,
                        cArray, indexOfCarray, numberCoefficients-1);
	   indexOfCarray = indexOfCarray + numberCoefficients-1;
	}        
    }

    fclose(outputStateFilePtr);
}
