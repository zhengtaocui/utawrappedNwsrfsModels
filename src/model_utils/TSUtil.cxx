#include <string.h>
#include <stdlib.h>
#include "TSUtil.h"
#include "resj/TSDate.h"
#include "Method.h"

TSDate TSUtil::getTSDateFromString(char *date_string)
{
    TSDate date;

    if (!date_string)
    {
        return date;
    }

    int len = strlen(date_string);

    // Handle short format MM/DD (5 characters)
    if (len == 5 && date_string[2] == '/')
    {
        // This is a short format date like "01/15"
        char tmp[250];

        // Extract month
        strncpy(tmp, date_string, 2);
        tmp[2] = '\0';
        date.setMonth(atoi(tmp));

        // Extract day
        strncpy(tmp, &date_string[3], 2);
        tmp[2] = '\0';
        date.setDay(atoi(tmp));

        // Set default time components
        date.setHour(0);
        date.setMinute(0);
        date.setSecond(0);
        date.setHSecond(0);

        // Set year to current model year if available
        TSDate forecastDate = Method::getForecastDate1();
        if (forecastDate.getYear() != 0)
        {
            date.setYear(forecastDate.getYear());
        }

        return date;
    }

    // Handle special case for "01_01" format
    if (len == 5 && date_string[2] == '_')
    {
        // This is a format like "01_01"
        char tmp[250];

        // Extract month
        strncpy(tmp, date_string, 2);
        tmp[2] = '\0';
        date.setMonth(atoi(tmp));

        // Extract day
        strncpy(tmp, &date_string[3], 2);
        tmp[2] = '\0';
        date.setDay(atoi(tmp));

        // Set default time components
        date.setHour(0);
        date.setMinute(0);
        date.setSecond(0);
        date.setHSecond(0);

        // Set year to current model year if available
        TSDate forecastDate = Method::getForecastDate1();
        if (forecastDate.getYear() != 0)
        {
            date.setYear(forecastDate.getYear());
        }

        return date;
    }

    // Extract the month and day first for standard formats
    char tmp[250];
    strncpy(tmp, date_string, 2);
    tmp[2] = '\0';
    date.setMonth(atoi(tmp));

    strncpy(tmp, &date_string[3], 2);
    tmp[2] = '\0';
    date.setDay(atoi(tmp));

    // Set default time components
    date.setHour(0);
    date.setMinute(0);
    date.setSecond(0);
    date.setHSecond(0);

    // Handle different date string formats
    if (len == 8)
    {
        if (date_string[5] == '_')
        {
            strncpy(tmp, &date_string[6], 2);
            tmp[2] = '\0';
            date.setHour(atoi(tmp));
        }
        else
        {
            sprintf(tmp, "19%s", &date_string[6]);
            tmp[4] = '\0';
            date.setYear(atoi(tmp));
        }
    }
    else if (len == 10)
    {
        if (date_string[5] == '_')
        {
            sprintf(tmp, "0%s", &date_string[6]);
            tmp[2] = '\0';
            date.setHour(atoi(tmp));
        }
        else
        {
            strncpy(tmp, &date_string[6], 4);
            tmp[4] = '\0';
            date.setYear(atoi(tmp));

            strncpy(tmp, &date_string[9], 2);
            tmp[2] = '\0';
            date.setHour(atoi(tmp));
        }
    }
    else if (len == 11)
    {
        if (date_string[5] == '_')
        {
            strncpy(tmp, &date_string[6], 2);
            tmp[2] = '\0';
            date.setHour(atoi(tmp));

            sprintf(tmp, &date_string[9], 2);
            tmp[2] = '\0';
            date.setMinute(atoi(tmp));
        }
        else
        {
            sprintf(tmp, "19%s", &date_string[6]);
            tmp[4] = '\0';
            date.setYear(atoi(tmp));

            strncpy(tmp, &date_string[9], 2);
            tmp[2] = '\0';
            date.setHour(atoi(tmp));
        }
    }
    else if (len == 14)
    {
        strncpy(tmp, &date_string[12], 2);
        tmp[2] = '\0';
        date.setMinute(atoi(tmp));

        strncpy(tmp, &date_string[9], 2);
        tmp[2] = '\0';
        date.setHour(atoi(tmp));
    }
    else if (len == 5)
    {
        // Extract the month and day
        char tmp[3];
        strncpy(tmp, date_string, 2);
        tmp[2] = '\0';
        date.setMonth(atoi(tmp));

        strncpy(tmp, &date_string[3], 2);
        tmp[2] = '\0';
        date.setDay(atoi(tmp));

        // Set default time components
        date.setHour(0);
        date.setMinute(0);
        date.setSecond(0);
        date.setHSecond(0);

        // Set year to current model year if available
        TSDate forecastDate = Method::getForecastDate1();
        if (forecastDate.getYear() != 0)
        {
            date.setYear(forecastDate.getYear());
            date.setHour(forecastDate.getHour());
            date.setMinute(forecastDate.getMinute());
            date.setSecond(forecastDate.getSecond());
            date.setHSecond(forecastDate.getHSecond());
        }
        else
        {
            date.setYear(0); // Default if no forecast date available
        }
    }
    else
    {
        // For any other format, set year to current model year if available
        TSDate forecastDate = Method::getForecastDate1();
        if (forecastDate.getYear() != 0)
        {
            date.setYear(forecastDate.getYear());
        }
    }

    return date;
}

TSDate TSUtil::getTSDateFromShortString(char *date_string)
{
    TSDate date;

    if (!date_string || strlen(date_string) != 5)
    {
        return date;
    }

    // Extract the month and day
    char tmp[3];
    strncpy(tmp, date_string, 2);
    tmp[2] = '\0';
    date.setMonth(atoi(tmp));

    strncpy(tmp, &date_string[3], 2);
    tmp[2] = '\0';
    date.setDay(atoi(tmp));

    // Set default time components
    date.setHour(0);
    date.setMinute(0);
    date.setSecond(0);
    date.setHSecond(0);

    // Set year to current model year if available
    TSDate forecastDate = Method::getForecastDate1();
    if (forecastDate.getYear() != 0)
    {
        date.setYear(forecastDate.getYear());
        date.setHour(forecastDate.getHour());
        date.setMinute(forecastDate.getMinute());
        date.setSecond(forecastDate.getSecond());
        date.setHSecond(forecastDate.getHSecond());
    }
    else
    {
        date.setYear(0); // Default if no forecast date available
    }

    return date;
}

// TSDate TSUtil::getTSDateFromShortString(char* date_string)
// {
//     TSDate date;

//     if (!date_string || strlen(date_string) != 5) {
//         return date;
//     }

//     // Extract the month and day
//     char tmp[3];
//     strncpy(tmp, date_string, 2);
//     tmp[2] = '\0';
//     date.setMonth(atoi(tmp));

//     strncpy(tmp, &date_string[3], 2);
//     tmp[2] = '\0';
//     date.setDay(atoi(tmp));

//     // Set default time components
//     date.setHour(0);
//     date.setMinute(0);
//     date.setSecond(0);
//     date.setHSecond(0);

//     // Set year to current model year if available
//     TSDate forecastDate = Method::getForecastDate1();
//     if (forecastDate.getYear() != 0) {
//         date.setYear(forecastDate.getYear());
//     } else {
//         date.setYear(0);  // Default if no forecast date available
//     }

//     return date;
// }
