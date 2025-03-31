#include "MethodFactory.h"
#include "SetRelease.h"
#include "SetElevation.h"
#include "PumpOperation.h"
#include "WaterPump.h"
#include <strings.h>

Method* MethodFactory::createMethod(char* type, Component* owner) {
    if(!strcasecmp(type, "SETRELEASE")) {
        return new SetRelease((Reservoir*)owner);
    }
    else if(!strcasecmp(type, "SETELEVATION")) {
        return new SetElevation((Reservoir*)owner);
    }
    else if(!strcasecmp(type, "PUMPOPERATION")) {
        return new PumpOperation((WaterPump*)owner);
    }
    return NULL;
}