clang++ -std=c++17 -Wall -Wextra -c -o greet.o greet.cpp
clang++ -std=c++17 -Wall -Wextra -c -o greet_main.o greet_main.cpp

# One object defines the function; the other asks for it and defines main.
echo "greet.o:"
nm -g greet.o | awk '{ print $(NF-1), $NF }' | sort

echo "greet_main.o:"
nm -g greet_main.o | awk '{ print $(NF-1), $NF }' | sort
