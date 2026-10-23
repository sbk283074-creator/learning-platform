printf '%s\n' -d argout Main.java Banner.java Version.java > args.txt
echo "--- the arg file ---"
cat args.txt
echo "--- javac @args.txt ---"
javac -Xlint:all -Werror @args.txt
java -cp argout Main

echo "--- --release is a promise about the runtime, not about the compiler ---"
cat > Point.java <<'EOF'
public record Point(int x, int y) {
}
EOF
javac --release 8 Point.java 2>&1 | grep 'error:'

echo "--- and -Werror promotes a warning to a build failure ---"
cat > OldUrl.java <<'EOF'
import java.net.URL;

public class OldUrl {
    public static void main(String[] args) throws Exception {
        System.out.println(new URL("https://example.com/").getHost());
    }
}
EOF
javac -Xlint:all OldUrl.java 2>&1 | tail -1
javac -Xlint:all -Werror OldUrl.java 2>&1 | grep 'error:'
