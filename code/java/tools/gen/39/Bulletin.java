import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.URLEncoder;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

/**
 * Bulletin: the complete service. JDK HTTP server, a bounded thread pool, one
 * route table, sessions in an HttpOnly cookie, one escaper, JSON logs, and a
 * shutdown that drains.
 */
public final class Bulletin {
    private final Config config;
    private final Store store;
    private final Session sessions;
    private final Log log;
    private final ExecutorService workers;
    private final HttpServer server;
    private final int port;

    public Bulletin(Config config) throws IOException {
        this.config = config;
        this.store = new Store();
        this.sessions = new Session();
        this.log = new Log();
        this.workers = new ThreadPoolExecutor(
                config.number("threads"), config.number("threads"),
                0, TimeUnit.MILLISECONDS,
                new ArrayBlockingQueue<>(config.number("queue")),
                new ThreadPoolExecutor.AbortPolicy());
        this.server = HttpServer.create(
                new InetSocketAddress(config.get("host"), 0), 0);
        server.setExecutor(workers);
        server.createContext("/", this::route);
        server.start();
        this.port = server.getAddress().getPort();
    }

    public int port() {
        return port;
    }

    public Store store() {
        return store;
    }

    public Session sessions() {
        return sessions;
    }

    public Log log() {
        return log;
    }

    public static void main(String[] args) throws Exception {
        Config config = Config.defaults();
        config.set("threads", "4", "flag");
        config.set("queue", "8", "flag");
        config.validate();

        System.out.println("--- configuration ---");
        for (String line : config.printed()) {
            System.out.println(line);
        }
        System.out.println();
        Bulletin app = new Bulletin(config);
        app.demo();
        app.stop();
    }

    // ---------------------------------------------------------------- routing

    private void route(HttpExchange ex) throws IOException {
        String path = ex.getRequestURI().getPath();
        String method = ex.getRequestMethod();
        String cookie = ex.getRequestHeaders().getFirst("Cookie");
        String user = sessions.user(Session.cookie(cookie, "sid"));

        if ("/health".equals(path)) {
            send(ex, 200, "text/plain", "ok");
        } else if ("/login".equals(path) && "POST".equals(method)) {
            login(ex);
        } else if ("/api/messages".equals(path) && "GET".equals(method)) {
            if (user == null) {
                denied(ex);
            } else {
                send(ex, 200, "application/json", toJson(store.latest(20)));
            }
        } else if ("/api/messages".equals(path) && "POST".equals(method)) {
            if (user == null) {
                denied(ex);
            } else {
                Message m = store.add(user, form(read(ex), "body"));
                send(ex, 201, "application/json",
                        Json.obj("id", String.valueOf(m.id()),
                                "author", Json.str(m.author())));
            }
        } else if ("/".equals(path)) {
            if (user == null) {
                send(ex, 401, "text/html", "<h1>bulletin</h1><p>please sign in</p>");
            } else {
                send(ex, 200, "text/html", Page.index(store.latest(20), user));
            }
        } else {
            send(ex, 404, "text/plain", "not found");
        }
        log.line(method + " " + path, "status", String.valueOf(ex.getResponseCode()));
    }

    private void login(HttpExchange ex) throws IOException {
        String body = read(ex);
        String user = form(body, "user");
        String secret = form(body, "secret");
        if (!store.check(user, secret)) {
            send(ex, 401, "text/plain", "bad credentials");
            return;
        }
        String id = sessions.issue(user);
        ex.getResponseHeaders().add("Set-Cookie", Session.cookieHeader(id));
        send(ex, 200, "text/plain", "welcome");
    }

    private void denied(HttpExchange ex) throws IOException {
        send(ex, 401, "application/json", Json.obj("error", Json.str("unauthorized")));
    }

    private static String toJson(List<Message> messages) {
        String[] items = new String[messages.size()];
        for (int i = 0; i < items.length; i++) {
            Message m = messages.get(i);
            items[i] = Json.obj("id", String.valueOf(m.id()),
                    "author", Json.str(m.author()), "body", Json.str(m.body()));
        }
        return Json.obj("messages", Json.arr(items));
    }

    // ----------------------------------------------------------------- plumbing

    static String read(HttpExchange ex) throws IOException {
        try (InputStream in = ex.getRequestBody()) {
            return new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
    }

    static String form(String body, String name) {
        for (String part : body.split("&")) {
            int eq = part.indexOf('=');
            if (eq > 0 && part.substring(0, eq).equals(name)) {
                return URLDecoder.decode(part.substring(eq + 1), StandardCharsets.UTF_8);
            }
        }
        return "";
    }

    static void send(HttpExchange ex, int status, String type, String body)
            throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", type);
        ex.sendResponseHeaders(status, bytes.length);
        try (OutputStream out = ex.getResponseBody()) {
            out.write(bytes);
        }
    }

    // -------------------------------------------------------------- the client

    public record Reply(int status, String body, String cookie) {
    }

    public Reply call(String method, String path, String body, String cookie)
            throws IOException {
        HttpURLConnection c = (HttpURLConnection) URI
                .create("http://127.0.0.1:" + port + path).toURL().openConnection();
        c.setRequestMethod(method);
        if (cookie != null) {
            c.setRequestProperty("Cookie", cookie);
        }
        if (body != null) {
            c.setDoOutput(true);
            try (OutputStream out = c.getOutputStream()) {
                out.write(body.getBytes(StandardCharsets.UTF_8));
            }
        }
        int status = c.getResponseCode();
        InputStream stream = status < 400 ? c.getInputStream() : c.getErrorStream();
        String text;
        try (InputStream in = stream) {
            text = in == null ? "" : new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
        return new Reply(status, text, c.getHeaderField("Set-Cookie"));
    }

    // ----------------------------------------------------------------- the demo

    public void demo() throws Exception {
        System.out.println("--- the service, driven end to end ---");

        Reply health = call("GET", "/health", null, null);
        System.out.println("GET    /health       -> " + health.status() + " " + health.body());

        Reply anon = call("GET", "/api/messages", null, null);
        System.out.println("GET    /api/messages -> " + anon.status() + " " + anon.body());

        Reply bad = call("POST", "/login", "user=ada&secret=wrong", null);
        System.out.println("POST   /login        -> " + bad.status() + " " + bad.body());

        Reply good = call("POST", "/login", "user=ada&secret=lovelace", null);
        System.out.println("POST   /login        -> " + good.status() + " " + good.body());

        String sid = Session.cookie(good.cookie(), "sid");
        System.out.println("session id length    : " + sid.length());
        System.out.println("session id is hex    : " + sid.matches("[0-9a-f]{32}"));
        String cookie = "sid=" + sid;

        Reply list = call("GET", "/api/messages", null, cookie);
        System.out.println("GET    /api/messages -> " + list.status());
        System.out.println("well-formed envelope : "
                + list.body().startsWith("{\"messages\":["));
        for (Message m : store.latest(20)) {
            System.out.println("  " + m.id() + "  " + Json.str(m.author())
                    + "  " + Json.str(m.body()));
        }

        String payload = "body="
                + URLEncoder.encode("hi <script>alert(1)</script>", StandardCharsets.UTF_8);
        Reply post = call("POST", "/api/messages", payload, cookie);
        System.out.println("POST   /api/messages -> " + post.status() + " " + post.body());

        Reply page = call("GET", "/", null, cookie);
        System.out.println("GET    /             -> " + page.status() + " html");
        System.out.println("script tags in html  : " + count(page.body(), "<script"));
        System.out.println("escaped instead      : "
                + page.body().contains("&lt;script&gt;"));

        Reply missing = call("GET", "/nope", null, cookie);
        System.out.println("GET    /nope         -> " + missing.status()
                + " " + missing.body());

        System.out.println();
        System.out.println("sessions issued      : " + sessions.active());
        System.out.println("messages stored      : " + store.size());
        System.out.println("log lines            : " + log.count());
    }

    static int count(String haystack, String needle) {
        int n = 0;
        int at = 0;
        while ((at = haystack.indexOf(needle, at)) >= 0) {
            n++;
            at += needle.length();
        }
        return n;
    }

    /**
     * Stop accepting, let what is queued finish, then stop the workers. Returns
     * whether the workers actually ended, which is the only proof that a
     * shutdown worked.
     */
    public boolean stop() {
        server.stop(0);
        workers.shutdown();
        try {
            boolean ended = workers.awaitTermination(5, TimeUnit.SECONDS);
            System.out.println("workers stopped      : " + ended);
            return ended;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return false;
        }
    }
}
