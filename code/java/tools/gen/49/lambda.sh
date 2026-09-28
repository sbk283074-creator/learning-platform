echo "--- three lambdas, disassembled: the bodies are synthetic static methods ---"
javap -c -p -cp out Lambdas

echo "--- how many synthetic lambda methods javac added ---"
javap -p -cp out Lambdas | grep -c lambda

echo "--- every class file the library produced ---"
ls out/*.class | sed 's|out/||' | sort

echo "--- and how many of those are lambdas ---"
ls out/ | grep -c lambda || true

echo "--- the factory every call site binds through ---"
javap -v -cp out Lambdas | grep -o "LambdaMetafactory.metafactory" | head -1
