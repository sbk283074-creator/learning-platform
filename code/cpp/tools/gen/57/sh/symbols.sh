echo "the caller's object file:"
nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort

echo "inside the archive:"
ar t libstack.a

echo "what the archive defines:"
nm -g libstack.a | awk 'NF >= 2 { print $(NF-1), $NF }' | sort
