# Two languages, two compilers, one program. This is the whole of C/C++
# interop: the C file goes to the C compiler and the C++ files go to the C++
# compiler, and the two meet at the linker -- which is the only place that
# can join them, because neither compiler knows the other exists.
CC       = clang
CXX      = clang++
CFLAGS   = -std=c17 -Wall -Wextra -Werror
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o square.o
	$(CXX) -o prog main.o square.o

main.o: main.cpp
	$(CXX) $(CXXFLAGS) -c -o main.o main.cpp

square.o: square.c square.h
	$(CC) $(CFLAGS) -c -o square.o square.c

.PHONY: clean
clean:
	rm -f prog *.o
