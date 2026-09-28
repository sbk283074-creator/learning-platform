echo "--- the loaders, and who delegates to whom ---"
java -cp out Runner chain

echo "--- and a JDK class, asked for through the app loader ---"
java -cp out Runner delegate
