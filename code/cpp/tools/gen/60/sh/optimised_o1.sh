#!/bin/sh
# The cache experiment at a third optimisation level. The verdicts at 2x and at
# 16x are the two ends of the ladder the program prints; the interesting reading
# is the one in the middle, which changes as the compiler starts vectorising.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O1 cache.cpp -o cache_o1
./cache_o1
