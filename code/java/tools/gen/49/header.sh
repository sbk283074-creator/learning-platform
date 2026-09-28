echo "--- the first eight bytes: magic, minor version, major version ---"
od -An -tx1 -N8 out/Arithmetic.class | awk '{$1=$1; print}'

echo "--- the same source, compiled for an older release ---"
rm -rf out17
mkdir -p out17
javac --release 17 -d out17 Arithmetic.java
od -An -tx1 -N8 out17/Arithmetic.class | awk '{$1=$1; print}'

echo "--- and javap reads the same two numbers out of the header ---"
javap -v -cp out Arithmetic | grep -E "minor version|major version"

echo
echo "--- the access flags of the class ---"
javap -v -cp out Arithmetic | grep -m1 "flags:"
