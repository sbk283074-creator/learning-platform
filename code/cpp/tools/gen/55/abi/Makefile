# One header-only library, two versions of it, and three object files that do
# not agree about what a Config is. Read what this build does NOT do: it does
# not fail. There is no version number to compare, no symbol that differs, and
# nothing for the linker to notice.
CXX      = clang++
CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

prog: main.o reader.o writer.o
	$(CXX) -o prog main.o reader.o writer.o

# These two are compiled against version 2.
main.o: main.cpp v2/config.hpp
	$(CXX) $(CXXFLAGS) -Iv2 -c -o main.o main.cpp

reader.o: reader.cpp v2/config.hpp
	$(CXX) $(CXXFLAGS) -Iv2 -c -o reader.o reader.cpp

# And this one against version 1, because nobody rebuilt it.
writer.o: writer.cpp v1/config.hpp
	$(CXX) $(CXXFLAGS) -Iv1 -c -o writer.o writer.cpp

.PHONY: clean
clean:
	rm -f prog *.o
