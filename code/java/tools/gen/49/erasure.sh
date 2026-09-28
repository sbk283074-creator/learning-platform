echo "--- two methods, two type arguments, one parameter type ---"
javap -c -p -s -cp out Erased | sed -n '/firstString/,$p'

echo "--- the subclass needed two extra methods to stay a Box ---"
javap -c -p -s -cp out StringBox | sed -n '/public void set(java.lang.String)/,$p'

echo "--- and the extra ones are marked as what they are ---"
javap -v -p -cp out StringBox | grep "ACC_BRIDGE"

echo "--- the generic type is an attribute, not a descriptor ---"
javap -v -p -cp out StringBox | grep "^Signature:"
