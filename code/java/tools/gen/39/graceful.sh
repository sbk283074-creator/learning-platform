cat > Graceful.java <<'EOF'
public class Graceful {
    public static void main(String[] args) throws Exception {
        Config config = Config.defaults();
        config.set("threads", "4", "flag");
        config.set("queue", "8", "flag");
        config.validate();

        Bulletin app = new Bulletin(config);
        String sid = "sid=" + Session.cookie(
                app.call("POST", "/login", "user=ada&secret=lovelace", null).cookie(),
                "sid");

        for (int i = 0; i < 5; i++) {
            app.call("POST", "/api/messages", "body=request-" + i, sid);
        }
        System.out.println("requests served  : " + app.log().count());
        System.out.println("messages stored  : " + app.store().size());
        System.out.println("sessions active  : " + app.sessions().active());

        System.out.println();
        System.out.println("--- every log line, in order ---");
        for (String line : app.log().lines()) {
            System.out.println(line);
        }

        System.out.println();
        app.stop();
        System.out.println("a stop that returns true is a stop that drained");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Graceful.java
java -cp out Graceful
