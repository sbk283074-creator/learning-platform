clang++ -std=c++17 -Wall -Wextra -c -o square.o square.cpp
clang++ -std=c++17 -Wall -Wextra -c -o main.o main.cpp

# nm prints a type letter before each name: T is a definition in the text
# section, U is an unresolved reference to something else. Keeping the letter is
# the whole point -- the same name can be either, in two different files.
#
# The last two fields are taken, not the first two: a defined symbol is printed
# as "address T name" but an undefined one as just "U name", so $2 alone would
# give the type for one line and the name for the next.
echo "main.o:"
nm -g main.o | awk '{ print $(NF-1), $NF }' | sort

echo "square.o:"
nm -g square.o | awk '{ print $(NF-1), $NF }' | sort

echo "the link pairs each U with a T of the same name:"
clang++ -std=c++17 -o prog main.o square.o
./prog
