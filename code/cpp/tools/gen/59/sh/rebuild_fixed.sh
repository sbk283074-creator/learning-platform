#!/bin/sh
# The same edit, against the Makefile that records what each object file
# actually depends on. -MMD writes a .d file beside each .o, and -include reads
# them back on the next run, so make finally knows about the header.
make clean >/dev/null
make >/dev/null
echo "build is up to date; now edit the same header"
# Same reason as the naive transcript: the edit has to be unambiguously later
# than the objects it should invalidate, or the count depends on timing.
sleep 1
touch core/domain.hpp
n=$(make -n | grep -c -- '-c ')
printf '%s translation units rebuild\n' "$n"
