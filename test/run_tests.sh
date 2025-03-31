#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Create logs directory
mkdir -p logs

# Set up build directory
BUILD_DIR="build"
mkdir -p $BUILD_DIR
cd $BUILD_DIR

# Configure with CMake
echo "Configuring tests with CMake..."
cmake .. > ../logs/cmake_output.log 2>&1
if [ $? -ne 0 ]; then
    echo -e "${RED}CMake configuration failed. Check logs/cmake_output.log for details${NC}"
    exit 1
fi

# Build tests
echo "Building tests..."
make -j4 > ../logs/build_output.log 2>&1
if [ $? -ne 0 ]; then
    echo -e "${RED}Build failed. Check logs/build_output.log for details${NC}"
    exit 1
fi

# Run tests and save output
echo "Running tests..."
./reservoir_basic_tests --gtest_output="xml:../logs/test_results.xml" | tee ../logs/test_output.log

# Check if tests passed
if [ ${PIPESTATUS[0]} -eq 0 ]; then
    echo -e "${GREEN}All tests passed successfully!${NC}"
else
    echo -e "${RED}Some tests failed. Check logs/test_output.log for details${NC}"
    exit 1
fi