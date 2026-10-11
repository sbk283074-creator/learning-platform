#!/bin/sh
# Chapter 68 -- sh/hardening.sh
#
# One source, five builds. The question a mitigation has to answer is not
# "does it exist" but "does it catch THIS defect", and the only way to find out
# is to build the same program each way and watch what it does.
#
# The listing `field.cpp` has already been built as `./prog` by the time this
# runs. Everything else here is built from the same source.

set -u

CXX=clang++
FLAGS="-std=c++17 -Wall -Wextra -Werror"

status() {
    "$@" >/dev/null 2>&1
    echo $?
}

# 1. the build the harness made: whatever this toolchain does by default
DEFAULT=$(status ./prog 12)

# 2. the same source with the protector switched off
$CXX $FLAGS -fno-stack-protector -o off field.cpp || exit 1
OFF=$(status ./off 12)

# 3. the address sanitizer. The braces keep the shell's own "Abort trap" notice
#    off stderr: the report is the file, and the exit status is the verdict.
$CXX $FLAGS -fsanitize=address -g -o asan field.cpp || exit 1
{ ./asan 12 >/dev/null 2>asan.txt; } 2>/dev/null
ASAN_STATUS=$?
ASAN=$(grep -c "stack-buffer-overflow" asan.txt)

# 4. the static analyzer, on the source with the defect
$CXX -std=c++17 --analyze -Xanalyzer -analyzer-output=text field.cpp 2>analyze.txt
ANALYZE=$(grep -c "warning:" analyze.txt)

# 5. _FORTIFY_SOURCE: does it put a checked call in the object at all?
$CXX $FLAGS -O2 -D_FORTIFY_SOURCE=2 -S -o fortify.s field.cpp || exit 1
FORTIFY=$(grep -c "memcpy_chk" fortify.s)

printf 'one source, five builds -- a 12-byte copy into an 8-byte field\n\n'
printf '%-28s %5s   %s\n' 'build' 'exit' 'verdict'
printf '%-28s %5s   %s\n' 'default' "$DEFAULT" 'died'
printf '%-28s %5s   %s\n' '-fno-stack-protector' "$OFF" 'ran to completion'
printf '%-28s %5s   %s\n' '-fsanitize=address' "$ASAN_STATUS" \
    "names the defect: $([ "$ASAN" -gt 0 ] && echo yes || echo no)"
printf '\n'
printf '%-28s %s\n' 'check' 'result'
printf '%-28s %s\n' 'clang --analyze' "warnings: $ANALYZE"
printf '%-28s %s\n' '-D_FORTIFY_SOURCE=2 -O2' "checked memcpy calls: $FORTIFY"
