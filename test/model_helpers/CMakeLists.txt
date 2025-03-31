# Add test_executeEvaluation
add_executable(test_executeEvaluation 
    test_executeEvaluation.cpp
)

target_include_directories(test_executeEvaluation 
    PRIVATE 
    ${CMAKE_SOURCE_DIR}/src
    ${CMAKE_SOURCE_DIR}/src/model_helpers
    ${CMAKE_CURRENT_SOURCE_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}/mocks
)

target_link_libraries(test_executeEvaluation 
    PRIVATE
    gtest 
    gtest_main 
    pthread
)

add_test(NAME test_executeEvaluation 
    COMMAND test_executeEvaluation
)
