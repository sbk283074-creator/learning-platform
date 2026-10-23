cat > Constant.java <<'EOF'
public class Constant {
    public static final int LIMIT = 10;
}
EOF
cat > UsesConstant.java <<'EOF'
public class UsesConstant {
    static int limit() {
        return Constant.LIMIT;
    }

    public static void main(String[] args) {
        System.out.println("the caller prints " + limit());
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Constant.java UsesConstant.java

echo "--- what the caller's bytecode contains for Constant.LIMIT ---"
javap -c -p -cp out UsesConstant | sed -n '/static int limit/,/^$/p'

echo "--- change LIMIT to 20 and recompile only Constant ---"
cat > Constant.java <<'EOF'
public class Constant {
    public static final int LIMIT = 20;
}
EOF
javac -Xlint:all -Werror --release 21 -d out Constant.java
java -cp out UsesConstant

echo "--- and recompile the caller too ---"
javac -Xlint:all -Werror --release 21 -d out UsesConstant.java
java -cp out UsesConstant
