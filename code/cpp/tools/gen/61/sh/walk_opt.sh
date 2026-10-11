#!/bin/sh
# The traversal, compiled the way real code is compiled. The source is the
# listing this block is seeded with; only the flags change. This is the block
# that makes the point: at the book's default level neither verdict holds, and
# with -O2 both do.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O2 walk.cpp -o walk_opt
./walk_opt
