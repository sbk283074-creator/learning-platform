clang++ -std=c++17 -Wall -Wextra -c -o square.o square.cpp
clang++ -std=c++17 -Wall -Wextra -c -o main.o main.cpp

# The same source name, two linker names. That is the whole of how overloading
# survives a flat namespace.
echo "square.o:"
nm -g square.o | awk '{ print $(NF-1), $NF }' | sort

echo "main.o:"
nm -g main.o | awk '{ print $(NF-1), $NF }' | sort

clang++ -std=c++17 -o prog main.o square.o
./prog
