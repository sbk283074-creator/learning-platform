cat > Escaping.java <<'EOF'
public class Escaping {
    public static void main(String[] args) {
        String awkward = "a\"b\\c\nd\te";
        System.out.println("raw          : " + awkward.replace("\n", "\\n").replace("\t", "\\t"));
        System.out.println("as json      : " + Json.str(awkward));
        System.out.println("round-trips  : " + Json.str(awkward).contains("\\n"));

        String xss = "<script>alert('x')</script>";
        System.out.println();
        System.out.println("html input   : " + xss);
        System.out.println("html output  : " + Page.escape(xss));
        System.out.println("tag survives : " + Page.escape(xss).contains("<script"));
        System.out.println("quote gone   : " + !Page.escape(xss).contains("'"));

        System.out.println();
        System.out.println("a control character is escaped, not emitted");
        System.out.println(Json.str("bell" + (char) 7));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Escaping.java
java -cp out Escaping
