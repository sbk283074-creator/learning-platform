# The comparison counts do not depend on the optimiser. The harness already
# built `prog` from this source with no -O flag; build the same source again
# with -O2 and compare the two transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_opt sortcount.cpp

./prog > default.txt
./prog_opt > opt2.txt

if cmp -s default.txt opt2.txt; then
    echo "the -O2 transcript is identical to the default build: yes"
else
    echo "the -O2 transcript is identical to the default build: no"
fi
tail -n 1 opt2.txt
