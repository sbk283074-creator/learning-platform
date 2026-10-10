# A static library and a program linked against it. This is what "using a C
# library" actually looks like: one archive of object files, one header, and a
# link line that names the archive.
CC       = clang
CXX      = clang++
CFLAGS   = -std=c17 -Wall -Wextra -Werror
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o libstack.a
	$(CXX) -o prog main.o libstack.a

# `ar rcs` replaces or appends a member and writes an index, which is what
# lets the linker look a symbol up by name inside the archive.
libstack.a: stack.o
	ar rcs libstack.a stack.o

main.o: main.cpp stack.h
	$(CXX) $(CXXFLAGS) -c -o main.o main.cpp

stack.o: stack.c stack.h
	$(CC) $(CFLAGS) -c -o stack.o stack.c

.PHONY: clean
clean:
	rm -f prog *.o *.a
