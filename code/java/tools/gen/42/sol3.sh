cat > Rebind.java <<'EOF'
import java.util.HashMap;
import java.util.Map;

public class Rebind {
    public static void main(String[] args) {
        Map<Integer, String> bindings = new HashMap<>();
        bindings.put(37, Keys.LEFT);
        bindings.put(39, Keys.RIGHT);
        bindings.put(32, Keys.JUMP);

        System.out.println("37 -> " + bindings.getOrDefault(37, ""));
        System.out.println("32 -> " + bindings.getOrDefault(32, ""));
        System.out.println("99 -> '" + bindings.getOrDefault(99, "") + "'");

        bindings.put(65, Keys.LEFT);
        bindings.put(37, Keys.QUIT);
        System.out.println();
        System.out.println("after rebinding on the arrow keys");
        System.out.println("37 -> " + bindings.getOrDefault(37, ""));
        System.out.println("65 -> " + bindings.getOrDefault(65, ""));
        System.out.println("the game still asks for " + Keys.LEFT);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Rebind.java
java -cp out Rebind
