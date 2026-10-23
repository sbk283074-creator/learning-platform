# The same three files, built twice. This is the whole tooling claim of the
# chapter: a sanitizer is not a different program, it is the same program with a
# different build. The plain build of a use-after-free runs to completion, which
# is exactly why the defect survives review; the sanitised build is the one that
# stops.
set -e

clang++ -std=c++17 -Wall -Wextra -Werror -o plain main.cpp token.cpp
echo "the plain build compiled without complaint: yes"

clang++ -std=c++17 -Wall -Wextra -fsanitize=address -g -o checked main.cpp token.cpp
echo "the sanitised build came from the same three files: yes"

if ./plain >/dev/null 2>&1; then
    echo "the plain build ran to completion: yes"
else
    echo "the plain build ran to completion: no"
fi

if ./checked >/dev/null 2>report.txt; then
    echo "the sanitised build was caught: no"
else
    echo "the sanitised build was caught: yes"
fi

if grep -q "heap-use-after-free" report.txt; then
    echo "the report names the defect: yes"
else
    echo "the report names the defect: no"
fi
