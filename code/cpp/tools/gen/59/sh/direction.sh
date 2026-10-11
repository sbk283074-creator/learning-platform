#!/bin/sh
# The dependency direction, asked of the preprocessor rather than of the author.
#
# `-MM` prints the *transitive* set of files a translation unit needs, so a
# violation one hop away shows up here even though the source file that caused
# it looks clean. clang always names the SDK settings file it read; that is a
# fact about this installation and not about the program, so it is not counted.
echo "layer      storage headers reachable"
for f in core/domain.cpp storage/memory_store.cpp app/report.cpp; do
    deps=$(clang++ -std=c++17 -I. -MM "$f" | tr '\\\n' ' ' | tr -s ' ')
    n=$(printf '%s\n' "$deps" | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
    printf '%-10s %s\n' "$(dirname "$f")" "$n"
done
# The composition root is measured last and named for itself. It is the one file
# whose job is to name a concrete store, so its count is the exception and not
# the rule -- and it is why the three rows above stop where they do.
deps=$(clang++ -std=c++17 -I. -MM app/main.cpp | tr '\\\n' ' ' | tr -s ' ')
n=$(printf '%s\n' "$deps" | tr ' ' '\n' | grep -c '^storage/.*\.hpp$')
printf '%-10s %s\n' "main" "$n"
