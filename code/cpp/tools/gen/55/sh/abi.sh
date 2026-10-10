# The build the Makefile does not do: the same sources, this time with the
# sanitizers on. Rebuilding every object file is the point -- a mismatch between
# translation units is invisible to a tool that only ever sees one at a time.
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv2 -c -o main.o main.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv2 -c -o reader.o reader.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -Iv1 -c -o writer.o writer.cpp
clang++ -fsanitize=address,undefined -o prog main.o reader.o writer.o

./prog

# The verdict is computed from the run, not asserted: a report goes to stderr,
# and a `text` fence only sees stdout, so the script has to look for itself.
if ./prog 2>&1 | grep -qE 'AddressSanitizer|runtime error'; then
    echo "the sanitizer reported something"
else
    echo "the sanitizer reported nothing"
fi
