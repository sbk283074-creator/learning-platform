# The one property a count has that a duration does not: it is the same on the
# next run, and on the next machine, and in a binary the optimiser has been
# through. Build the same model at two optimisation levels and compare the two
# transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O0 -o prog_o0 queue.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_o2 queue.cpp

./prog_o0 > o0.txt
./prog_o2 > o2.txt

if cmp -s o0.txt o2.txt; then
    echo "the -O2 counts are identical to the -O0 counts: yes"
else
    echo "the -O2 counts are identical to the -O0 counts: no"
fi

./prog_o0 > again.txt
if cmp -s o0.txt again.txt; then
    echo "a second run of the same binary is identical: yes"
else
    echo "a second run of the same binary is identical: no"
fi

# The same model, shown once: these are the counts the chapter quotes.
head -n 9 o2.txt
