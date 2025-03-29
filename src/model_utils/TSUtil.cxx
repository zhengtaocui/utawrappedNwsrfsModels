#include <string.h>
#include <stdlib.h>
#include <time.h>
#include "TSUtil.h"
#include "resj/TSDate.h"
#include "Method.h"
#include "logging.h"

TSDate TSUtil::parseSimpleDate(char* date_string) 
{
    char routine[] = "TSUtil::parseSimpleDate";
    TSDate result;
    
    // Make a copy of the input string since strtok modifies it
    char* temp = strdup(date_string);
    if (!temp) {
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Memory allocation failed", routine);
        return result;
    }

    // Parse MM/DD format
    char* token = strtok(temp, "/");
    if (!token) {
        free(temp);
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Invalid Date String format - expected MM/DD but got %s", 
            routine, date_string);
        return result;
    }
    
    int month = atoi(token);
    
    token = strtok(NULL, "/");
    if (!token) {
        free(temp);
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Invalid Date String format - expected DD after / but got %s", 
            routine, date_string);
        return result;
    }
    
    int day = atoi(token);
    free(temp);

    // Validate month and day
    if (month < 1 || month > 12) {
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Invalid month %d", routine, month);
        return result;
    }
    
    if (day < 1 || day > 31) {
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Invalid day %d", routine, day);
        return result;
    }

    // Get year from forecast date
    TSDate forecastDate = Method::getForecastDate1();
    int modelYear = forecastDate.getYear();
    
    // Debug output for forecast date
    logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
        "%s Forecast date: %s (year=%d)", 
        routine, forecastDate.toString(), modelYear);

    // Use current year if forecast date is invalid
    if (modelYear <= 0) {
        time_t now = time(NULL);
        struct tm* timeinfo = localtime(&now);
        modelYear = timeinfo->tm_year + 1900;
        logMessageWithArgsAndExitOnError(WARNING_LEVEL,
            "%s No valid forecast year, using current year %d", 
            routine, modelYear);
    }
    
    // Set the date components
    result.setYear(modelYear);
    result.setMonth(month);
    result.setDay(day);
    result.setHour(0);
    result.setMinute(0);
    result.setSecond(0);
    result.setHSecond(0);
    
    // Debug output for created date
    logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
        "%s Created date: %s from string %s", 
        routine, result.toString(), date_string);
        
    return result;
}

TSDate TSUtil::getTSDateFromString(char* date_string, int contextYear)
{
    char routine[] = "TSUtil::getTSDateFromString";
    TSDate result;
    
    if (!date_string || !*date_string) {
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Invalid Date String (null or empty)", routine);
        return result;
    }
    
    // Debug input
    logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
        "%s Processing date string: %s (contextYear=%d)", 
        routine, date_string, contextYear);
        
    // Make a copy of the input string
    char* temp = strdup(date_string);
    if (!temp) {
        logMessageWithArgsAndExitOnError(ERROR_LEVEL,
            "%s Memory allocation failed", routine);
        return result;
    }
    
    // Replace underscore with slash if present
    char* underscore = strchr(temp, '_');
    if (underscore) {
        *underscore = '/';
    }
    
    // Parse the date
    result = parseSimpleDate(temp);
    
    // Override year if context provided
    if (contextYear > 0) {
        result.setYear(contextYear);
    }
    
    free(temp);
    
    // Debug output
    logMessageWithArgsAndExitOnError(DEBUG_LEVEL,
        "%s Final result: %s", routine, result.toString());
        
    return result;
}
