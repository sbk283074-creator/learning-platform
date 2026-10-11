#!/bin/sh
# What "the implementation changed" costs, in the two designs.
#
# The edit is the same event in both cases -- somebody changed how the class
# works. It lands in a different file depending on where the members live, and
# the two numbers are the whole argument for the pointer.
make clean >/dev/null
make >/dev/null
./prog
echo "--- now change how the class works ---"
# make rebuilds when a prerequisite is strictly newer, so the edit has to be
# unambiguously later than the objects it should invalidate.
sleep 1
touch plain.hpp
printf 'members in the header:    %s translation units\n' \
    "$(make -n | grep -c -- '-c ')"
make >/dev/null
sleep 1
touch pimpl.cpp
printf 'members behind a pointer: %s translation unit\n' \
    "$(make -n | grep -c -- '-c ')"
