#!/bin/sh
# The same cache experiment, compiled the way real code is compiled. The source
# is the listing this block is seeded with; only the flags change. The optimiser
# can vectorise the sequential loop and cannot vectorise the strided one, so the
# gap widens -- and the verdict at the higher threshold flips.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O2 cache.cpp -o cache_opt
./cache_opt
