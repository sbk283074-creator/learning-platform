#!/bin/sh
# The program, and a census of what it is built from.
./prog
echo "--- translation units per layer ---"
for layer in core storage app; do
    printf '%-8s %s\n' "$layer" "$(ls "$layer"/*.cpp | wc -l | tr -d ' ')"
done
