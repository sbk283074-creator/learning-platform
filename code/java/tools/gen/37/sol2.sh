mkdir -p a b

cat > a/Db.java <<'EOF'
public class Db {
    public static String url() {
        return "jdbc:sqlite:old.db";
    }
}
EOF

cat > b/Db.java <<'EOF'
public class Db {
    public static String url() {
        return "jdbc:sqlite:new.db";
    }
}
EOF

cat > Ask.java <<'EOF'
public class Ask {
    public static void main(String[] args) {
        System.out.println(Db.url());
    }
}
EOF

javac -Xlint:all -Werror -d a a/Db.java
javac -Xlint:all -Werror -d b b/Db.java
javac -Xlint:all -Werror -cp a -d ask Ask.java

echo "--- one version ---"
java -cp ask:a Ask
echo "--- the other version ---"
java -cp ask:b Ask
echo "--- both present, old ahead of new ---"
java -cp a:b:ask Ask
echo "--- both present, new ahead of old ---"
java -cp b:a:ask Ask
echo
echo "there is no 'latest' and no 'closest': there is only the first one found"
