#ifndef MethodFactory_INCLUDED
#define MethodFactory_INCLUDED

#include "Method.h"
#include "Component.h"

class MethodFactory {
public:
    static Method* createMethod(char* type, Component* owner);
};

#endif