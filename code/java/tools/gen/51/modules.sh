echo "--- reflecting into a JDK class, with nothing opened ---"
java -cp out Runner modules

echo "--- and with the module opened on the command line ---"
java --add-opens java.base/java.lang=ALL-UNNAMED -cp out Runner modules
