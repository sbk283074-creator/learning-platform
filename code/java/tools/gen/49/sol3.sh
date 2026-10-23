echo "--- the generic class on its own: the type parameter is gone, and nothing bridges ---"
javap -c -p -s -cp out Box

echo "--- how many bridge methods Box has ---"
javap -v -p -cp out Box | grep -c ACC_BRIDGE || true

echo "--- and how many its subclass has ---"
javap -v -p -cp out StringBox | grep -c ACC_BRIDGE
