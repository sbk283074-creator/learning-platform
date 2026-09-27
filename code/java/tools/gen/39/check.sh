cat > Accept.java <<'EOF'
public class Accept {
    private static int failed;

    public static void main(String[] args) throws Exception {
        Config config = Config.defaults();
        config.set("threads", "4", "flag");
        config.set("queue", "8", "flag");
        config.validate();

        Bulletin app = new Bulletin(config);
        String sid = "sid=" + Session.cookie(
                app.call("POST", "/login", "user=ada&secret=lovelace", null).cookie(),
                "sid");

        check("health answers without a session",
                app.call("GET", "/health", null, null).status() == 200);
        check("a read without a session is refused",
                app.call("GET", "/api/messages", null, null).status() == 401);
        check("a read with a session is allowed",
                app.call("GET", "/api/messages", null, sid).status() == 200);
        check("a wrong password is refused",
                app.call("POST", "/login", "user=ada&secret=no", null).status() == 401);
        check("an unknown path is a 404",
                app.call("GET", "/nope", null, sid).status() == 404);

        app.call("POST", "/api/messages", "body=<script>alert(1)</script>", sid);
        check("the page never emits a live script tag",
                !app.call("GET", "/", null, sid).body().contains("<script"));
        check("stored text is still readable once unescaped",
                app.call("GET", "/api/messages", null, sid).body().contains("alert(1)"));

        check("the server shuts down and the workers end", app.stop());

        System.out.println();
        System.out.println("checks failed : " + failed);
    }

    static void check(String what, boolean ok) {
        System.out.println((ok ? "[ok]   " : "[FAIL] ") + what);
        if (!ok) {
            failed++;
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Accept.java
java -cp out Accept
