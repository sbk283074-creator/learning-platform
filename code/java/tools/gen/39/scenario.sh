cat > Xss.java <<'EOF'
public class Xss {
    public static void main(String[] args) {
        String payload = "<script>alert(document.cookie)</script>";

        String naive = "<li>" + payload + "</li>";
        String safe = "<li>" + Page.escape(payload) + "</li>";

        System.out.println("what was posted : " + payload);
        System.out.println();
        System.out.println("naive render    : " + naive);
        System.out.println("escaped render  : " + safe);
        System.out.println();
        System.out.println("naive has a live tag : " + naive.contains("<script"));
        System.out.println("safe has a live tag  : " + safe.contains("<script"));
        System.out.println("safe still readable  : " + safe.contains("document.cookie"));
        System.out.println();
        System.out.println("and the cookie is HttpOnly, so there is nothing to read:");
        System.out.println(Session.cookieHeader("deadbeef"));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Xss.java
java -cp out Xss
