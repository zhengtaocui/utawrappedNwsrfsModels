cmake_minimum_required(VERSION 3.10)
project(RESJ_Project CXX)

# Set CMake policies
cmake_policy(SET CMP0012 NEW)

# Enable testing
enable_testing()

# Find GTest package
find_package(GTest REQUIRED)
include(GoogleTest)

# Add include directories
include_directories(
    ${CMAKE_SOURCE_DIR}/src
    ${CMAKE_SOURCE_DIR}/src/model_helpers
    ${GTEST_INCLUDE_DIRS}
)

# Add subdirectories
add_subdirectory(test)

# Set C++ standard
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(SOURCES 
    ${SOURCES}
    src/model_topology/PumpOperation.cxx
    src/model_system/MethodFactory.cxx)

set(HEADERS
    ${HEADERS}
    include/PumpOperation.h
    include/MethodFactory.h)