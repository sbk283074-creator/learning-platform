cat > Sessions.java <<'EOF'
public class Sessions {
    public static void main(String[] args) {
        System.out.println("--- reading a Cookie header ---");
        System.out.println("no header      : '" + Session.cookie(null, "sid") + "'");
        System.out.println("one cookie     : " + Session.cookie("sid=abc123", "sid"));
        System.out.println("several        : " + Session.cookie("a=1; sid=xyz; b=2", "sid"));
        System.out.println("not present    : '" + Session.cookie("a=1; b=2", "sid") + "'");
        System.out.println("a lookalike    : '" + Session.cookie("sidx=9", "sid") + "'");

        System.out.println();
        System.out.println("--- writing one ---");
        System.out.println("header         : " + Session.cookieHeader("deadbeef"));
        System.out.println("HttpOnly       : " + Session.cookieHeader("x").contains("HttpOnly"));

        System.out.println();
        Session sessions = new Session();
        String id = sessions.issue("ada");
        System.out.println("id length      : " + id.length());
        System.out.println("id is hex      : " + id.matches("[0-9a-f]{32}"));
        System.out.println("resolves to    : " + sessions.user(id));
        System.out.println("unknown id     : " + sessions.user("nope"));
        System.out.println("active         : " + sessions.active());
        sessions.drop(id);
        System.out.println("after logout   : " + sessions.active());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sessions.java
java -cp out Sessions
