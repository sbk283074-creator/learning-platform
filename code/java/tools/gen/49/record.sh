echo "--- a record, disassembled: everything below the header is javac's ---"
javap -c -p -cp out Point

echo "--- the components, in a Record attribute ---"
javap -v -cp out Point | sed -n '/^Record:/,/^BootstrapMethods:/p' | sed '$d'

echo "--- how many call sites the generated methods are ---"
javap -c -p -cp out Point | grep -c invokedynamic

echo "--- and the one bootstrap they all share ---"
javap -v -cp out Point | grep -o "java/lang/runtime/ObjectMethods.bootstrap" | head -1

echo "--- built from the class, the component names, and a getter per component ---"
javap -v -cp out Point | sed -n '/Method arguments:/,/^InnerClasses/p'
