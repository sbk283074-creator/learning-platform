clang++ -std=c++17 -Wall -Wextra -Werror -c -o shapes.o shapes.cpp
clang++ -std=c++17 -Wall -Wextra -Werror -c -o main.o main.cpp

# Raw: exactly the strings the linker is given to match.
echo "shapes.o, as the linker sees it:"
nm -g shapes.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

# The same list, put back into the language it was written in.
echo "and the same names, demangled:"
nm -g shapes.o | awk 'NF >= 2 { print $(NF-1), $NF }' | c++filt | sort
