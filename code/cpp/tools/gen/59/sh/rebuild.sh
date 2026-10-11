#!/bin/sh
# A header edit, and what the build does about it.
#
# `make -n` prints the commands make *would* run without running them, so the
# answer is a number rather than a stopwatch reading. The naive Makefile knows
# that each object file comes from a source file. It has never been told that
# the source file includes a header.
cp Makefile.naive Makefile
make clean >/dev/null
make >/dev/null
echo "build is up to date; now edit one header"
# The sleep is not decoration. make rebuilds a target when its prerequisite is
# *strictly* newer, and a build followed immediately by a touch can land both in
# the same clock tick -- which would make this transcript depend on how fast the
# machine happened to be. One second makes the edit unambiguously later.
sleep 1
touch core/domain.hpp
make -n
