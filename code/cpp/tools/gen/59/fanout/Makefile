CXX       = clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -I.
DEPFLAGS  = -MMD -MP

OBJS = plain.o pimpl.o u1.o u2.o main.o
DEPS = $(OBJS:.o=.d)

prog: $(OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) $(DEPFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(DEPS) prog

-include $(DEPS)

.PHONY: clean
