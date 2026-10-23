#!/bin/sh
# The check from the previous block, run against a core that has been given one
# bad include. Nothing above core changes and the program still builds -- only
# the direction is broken, which is why it needs a check rather than a careful
# reviewer. Appending the include is this script playing the part of the commit
# that would have done it.
printf '\n#include "storage/memory_store.hpp"\n' >> core/domain.cpp
n=$(clang++ -std=c++17 -I. -MM core/domain.cpp | tr '\\\n' ' ' | tr -s ' ' \
    | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
printf 'core/domain.cpp now reaches %s storage headers\n' "$n"
make clean >/dev/null
if make >/dev/null 2>&1; then
    echo "and the program still builds:"
    ./prog
fi
