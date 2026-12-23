cmake_minimum_required(VERSION 3.20)
project(surakarta_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
add_compile_options(-Wall -Wextra -Wpedantic)
# GCC 13 memberi -Wstringop-overflow palsu pada vector::push_back setelah inlining
# (Release). Build dengan -fsanitize=address,undefined menjalankan semua test dan
# perft tanpa kesalahan memori, jadi peringatan ini dimatikan khusus untuk GCC.
if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
  add_compile_options(-Wno-stringop-overflow)
endif()

# Inti engine: papan, generator langkah, perft
add_library(surakarta_core src/board.cpp src/index.cpp src/retro.cpp)
target_include_directories(surakarta_core PUBLIC include)
# OpenMP untuk retrograde (E3.3); tanpa OpenMP kode tetap jalan di 1 thread.
find_package(OpenMP)
if(OpenMP_CXX_FOUND)
  target_link_libraries(surakarta_core PUBLIC OpenMP::OpenMP_CXX)
endif()

add_executable(surakarta_perft tools/perft.cpp)
target_link_libraries(surakarta_perft PRIVATE surakarta_core)

add_executable(surakarta_movegen_dump tools/movegen_dump.cpp)
target_link_libraries(surakarta_movegen_dump PRIVATE surakarta_core)

add_executable(surakarta_index tools/index_tool.cpp)
target_link_libraries(surakarta_index PRIVATE surakarta_core)

add_executable(surakarta_retro tools/retro_tool.cpp)
target_link_libraries(surakarta_retro PRIVATE surakarta_core)

enable_testing()
add_executable(test_board tests/test_board.cpp)
target_link_libraries(test_board PRIVATE surakarta_core)
add_test(NAME board COMMAND test_board)
add_executable(test_index tests/test_index.cpp)
target_link_libraries(test_index PRIVATE surakarta_core)
add_test(NAME index COMMAND test_index)
add_test(NAME index_verify_4 COMMAND surakarta_index verify --max-pieces 4)
add_test(NAME perft_reference COMMAND surakarta_perft)

# E10: kategori taktik penentu (lokal vs non-lokal) dari database
add_executable(surakarta_e10 tools/e10_categories.cpp)
target_link_libraries(surakarta_e10 PRIVATE surakarta_core)
