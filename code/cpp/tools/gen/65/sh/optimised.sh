# A count is the evidence for a performance question for exactly one reason: it
# does not move when the optimiser does. Build the same source twice and compare
# the two transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O0 -o prog_o0 lines.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_o2 lines.cpp

./prog_o0 > o0.txt
./prog_o2 > o2.txt

if cmp -s o0.txt o2.txt; then
    echo "the -O2 miss counts are identical to the -O0 miss counts: yes"
else
    echo "the -O2 miss counts are identical to the -O0 miss counts: no"
fi

# What the optimiser did move is the machine code. Counting the lines of the
# disassembly is a crude measure, and it is a count, so it is reproducible.
for level in 0 2; do
    lines=$(otool -tv "prog_o$level" | wc -l | tr -d ' ')
    echo "the -O$level build disassembles to $lines lines"
done

tail -n 2 o2.txt
