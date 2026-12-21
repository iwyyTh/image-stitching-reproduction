cmake_minimum_required(VERSION 3.16)

project(GES_GSP_Stitching LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_package(OpenCV REQUIRED)
find_package(Eigen3 REQUIRED)
find_package(OpenMP REQUIRED)

find_path(
    VLFEAT_INCLUDE_DIR
    NAMES vl/sift.h
)

find_library(
    VLFEAT_LIBRARY
    NAMES vl
)

if(NOT VLFEAT_INCLUDE_DIR OR NOT VLFEAT_LIBRARY)
    message(FATAL_ERROR "VLFeat not found")
endif()

set(OFFICIAL_CODE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/source/Code" CACHE PATH "Patched official Code directory")
set(RUN_TYPE "1" CACHE STRING "Official variant: 0 = GSP, 1 = GES-GSP")
if(NOT RUN_TYPE MATCHES "^[01]$")
    message(FATAL_ERROR "RUN_TYPE must be 0 or 1")
endif()
if(NOT EXISTS "${OFFICIAL_CODE_DIR}/Configure.h")
    message(FATAL_ERROR "Prepare the official source with scripts/prepare_source.sh first")
endif()

set(PROJECT_SOURCES
    main.cpp
    lsd.cpp

    Debugger/ColorMap.cpp
    Debugger/ErrorController.cpp
    Debugger/ImageDebugger.cpp
    Debugger/TimeCalculator.cpp

    Feature/FeatureController.cpp
    Feature/ImageData.cpp
    Feature/MultiImage.cpp

    Mesh/MeshGrid.cpp
    Mesh/MeshOptimization.cpp

    Stitching/APAP_Stitching.cpp
    Stitching/NISwGSP_Stitching.cpp
    Stitching/Parameter.cpp

    Util/Blending.cpp
    Util/InputParser.cpp
    Util/Statistics.cpp
    Util/Thin.cpp
    Util/EdgeDetection.cpp
    Util/Transform.cpp
)

list(TRANSFORM PROJECT_SOURCES PREPEND "${OFFICIAL_CODE_DIR}/")

add_executable(
    ges_stitching
    ${PROJECT_SOURCES}
)

target_compile_definitions(ges_stitching PRIVATE GES_GSP_RUN_TYPE=${RUN_TYPE})

target_include_directories(
    ges_stitching PRIVATE
    ${OFFICIAL_CODE_DIR}
    ${OpenCV_INCLUDE_DIRS}
    ${VLFEAT_INCLUDE_DIR}
)

target_link_libraries(
    ges_stitching PRIVATE
    ${OpenCV_LIBS}
    Eigen3::Eigen
    OpenMP::OpenMP_CXX
    ${VLFEAT_LIBRARY}
)
