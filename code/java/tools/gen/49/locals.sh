echo "--- LocalVariableTables in the build the harness made ---"
javap -c -l -p -cp out Arithmetic | grep -c LocalVariableTable

echo "--- the same source, compiled with -g, and counted again ---"
rm -rf outg
mkdir -p outg
javac -g -Xlint:all -Werror --release 21 -d outg Arithmetic.java
javap -c -l -p -cp outg Arithmetic | grep -c LocalVariableTable

echo "--- and now the names are there, with the slot each one occupies ---"
javap -c -l -p -cp outg Arithmetic | sed -n '/static long scale/,/^$/p'
