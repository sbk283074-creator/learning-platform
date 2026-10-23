echo "--- a switch over a sealed type is not a jump table ---"
javap -c -p -cp out Shapes | sed -n '/public static double area/,$p'

echo "--- it is a runtime lookup by class ---"
javap -v -cp out Shapes | grep -o "java/lang/runtime/SwitchBootstraps.typeSwitch" | head -1

echo "--- with the permitted classes as bootstrap arguments ---"
javap -v -cp out Shapes | sed -n '/Method arguments:/,/^InnerClasses/p'
