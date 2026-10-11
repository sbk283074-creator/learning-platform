CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.

OBJS = api.o main.o

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) prog

.PHONY: clean
