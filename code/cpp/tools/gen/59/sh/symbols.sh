#!/bin/sh
# What a versioned namespace actually buys, asked of the binary rather than of
# the header. `nm` lists the symbols the linker has; the address column is
# dropped because it is a fact about this build and not about the program.
./prog
echo "--- symbols the linker sees ---"
nm -g prog | grep 'scale' | awk 'NF >= 2 { print $(NF-1), $NF }'
