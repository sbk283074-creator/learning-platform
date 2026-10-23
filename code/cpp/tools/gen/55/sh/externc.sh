echo "square.o, compiled by clang:"
nm -g square.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

echo "main.o, compiled by clang++:"
nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
