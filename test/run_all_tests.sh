#!/bin/bash

# Set up error handling
set -e

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create logs directory structure
echo "Creating log directory structure..."
mkdir -p logs/{build,test_output,performance}

# Function to print section header
print_header() {
    echo -e "\n${YELLOW}=== $1 ===${NC}\n"
}

# Build tests
print_header "Building Tests"
mkdir -p build
cd build

# Configure with CMake
echo "Configuring with CMake..."
cmake .. > ../logs/build/cmake_output.log 2>&1 || {
    echo -e "${RED}CMake configuration failed. Check logs/build/cmake_output.log for details${NC}"
    exit 1
}

# Build the tests
echo "Building tests..."
make -j4 > ../logs/build/make_output.log 2>&1 || {
    echo -e "${RED}Build failed. Check logs/build/make_output.log for details${NC}"
    exit 1
}

cd ..

# Run all test suites
print_header "Running Tests"

# Array of test executables
TEST_EXECUTABLES=(
    "reservoir_basic_tests"
)

# Run each test suite
for test_exec in "${TEST_EXECUTABLES[@]}"; do
    echo "Running $test_exec..."
    
    # Run tests with XML output and performance data
    build/$test_exec \
        --gtest_output="xml:logs/test_output/${test_exec}_results.xml" \
        | tee logs/test_output/${test_exec}.log
    
    # Check test results
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo -e "${GREEN}✓ $test_exec passed successfully!${NC}"
    else
        echo -e "${RED}✗ $test_exec failed. Check logs/test_output/${test_exec}.log for details${NC}"
        FAILED_TESTS="$FAILED_TESTS $test_exec"
    fi
done

# Summarize results
print_header "Test Summary"
if [ -z "$FAILED_TESTS" ]; then
    echo -e "${GREEN}All test suites passed successfully!${NC}"
    exit 0
else
    echo -e "${RED}The following test suites failed:${NC}"
    for failed in $FAILED_TESTS; do
        echo "- $failed"
    done
    exit 1
fi