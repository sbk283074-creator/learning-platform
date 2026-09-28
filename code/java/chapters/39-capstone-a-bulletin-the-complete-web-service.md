---
chapter: 39
part: 6
title: CAPSTONE A — Bulletin, the Complete Web Service
summary: Track A assembled. Nine files that are a real service: configuration with provenance and a secret that never prints, JSON logging, a bounded thread pool behind the JDK HTTP server, sessions in an HttpOnly cookie, one escaper applied to every untrusted value, an acceptance test that drives the whole thing over a socket, and a runtime image built from what jdeps measured rather than from a guess.
minutes: 150
tags: [capstone, http, server, sessions, json, escaping, jlink, acceptance-test]
---

This is the chapter Part IV has been building towards. Everything before it was a piece: a server that
handles one request at a time (26), a router (27), a JSON parser (28), an HTML escaper (29), a bounded
pool (30), a memory model (31), a database layer (32–33), sessions (34), configuration and shutdown
(35), an end-to-end test (36), and a build (37–38). Here they go together, and the interesting part is
not any one of them — it is the seams.

A seam is where two pieces meet, and a seam is where the bugs are. The router meets the session store
and the question is whether an unknown cookie is a `null` or an exception. The handler meets the HTML
escaper and the question is whether every value went through it. The server meets the thread pool and
the question is what happens to the eleventh concurrent request. The program meets its configuration
and the question is whether a value that cannot work is caught at startup or at three in the morning.
Four seams, four decisions, and this chapter makes each of them explicitly.

Here is the whole service. Nine files, in dependency order, and it runs.

```java run-files
// ===== Version.java =====

public final class Version {
    private static final String BUILD = "1.0.0";

    private Version() {
    }

    public static String build() {
        return BUILD;
    }
}

// ===== Config.java =====

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Four layers, last one wins: defaults, then file, then environment, then flags.
 * Every value remembers where it came from, because "why is it doing that" is
 * almost always "somebody set it somewhere else".
 */
public final class Config {
    private static final List<String> KEYS =
            List.of("host", "maxBody", "port", "queue", "threads", "token");

    private final Map<String, String> values = new TreeMap<>();
    private final Map<String, String> origin = new TreeMap<>();

    private Config() {
    }

    public static Config defaults() {
        Config c = new Config();
        c.set("host", "127.0.0.1", "default");
        c.set("port", "8080", "default");
        c.set("threads", "4", "default");
        c.set("queue", "32", "default");
        c.set("maxBody", "4096", "default");
        c.set("token", "dev-token", "default");
        return c;
    }

    public void set(String key, String value, String from) {
        if (!KEYS.contains(key)) {
            throw new IllegalArgumentException("unknown key: " + key);
        }
        values.put(key, value);
        origin.put(key, from);
    }

    public String get(String key) {
        String v = values.get(key);
        if (v == null) {
            throw new IllegalStateException("key not set: " + key);
        }
        return v;
    }

    public int number(String key) {
        return Integer.parseInt(get(key));
    }

    /** Fails at startup, not at the first request that needs the value. */
    public void validate() {
        int port = number("port");
        if (port < 1 || port > 65535) {
            throw new IllegalArgumentException("port out of range: " + port);
        }
        if (number("threads") < 1) {
            throw new IllegalArgumentException("threads must be at least 1");
        }
        if (number("queue") < 1) {
            throw new IllegalArgumentException("queue must be at least 1");
        }
        if (number("maxBody") < 1) {
            throw new IllegalArgumentException("maxBody must be at least 1");
        }
        if (get("token").isEmpty()) {
            throw new IllegalArgumentException("token must not be empty");
        }
    }

    /** Safe to print: the secret is never in it. */
    public List<String> printed() {
        List<String> out = new ArrayList<>();
        for (String key : KEYS) {
            String shown = "token".equals(key) ? "<redacted>" : get(key);
            out.add(key + " = " + shown + "  (" + origin.get(key) + ")");
        }
        return out;
    }
}

// ===== Log.java =====

import java.util.ArrayList;
import java.util.List;

/**
 * One JSON object per line, with a sequence number instead of a timestamp so
 * that a transcript is reproducible. The secret never reaches a line.
 */
public final class Log {
    private final List<String> lines = new ArrayList<>();
    private int seq;

    public void line(String event, String... kv) {
        StringBuilder out = new StringBuilder();
        out.append("{\"seq\":").append(seq++).append(",\"event\":").append(Json.str(event));
        for (int i = 0; i < kv.length; i += 2) {
            out.append(",\"").append(kv[i]).append("\":").append(Json.str(kv[i + 1]));
        }
        lines.add(out.append("}").toString());
    }

    public int count() {
        return lines.size();
    }

    public List<String> lines() {
        return List.copyOf(lines);
    }
}

// ===== Json.java =====

public final class Json {
    private Json() {
    }

    public static String str(String s) {
        return "\"" + escape(s) + "\"";
    }

    public static String escape(String s) {
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"' -> out.append("\\\"");
                case '\\' -> out.append("\\\\");
                case '\n' -> out.append("\\n");
                case '\r' -> out.append("\\r");
                case '\t' -> out.append("\\t");
                default -> {
                    if (c < 0x20) {
                        String hex = "000" + Integer.toHexString(c);
                        out.append("\\u").append(hex.substring(hex.length() - 4));
                    } else {
                        out.append(c);
                    }
                }
            }
        }
        return out.toString();
    }

    public static String obj(String... kv) {
        StringBuilder out = new StringBuilder("{");
        for (int i = 0; i < kv.length; i += 2) {
            if (i > 0) {
                out.append(",");
            }
            out.append(str(kv[i])).append(":").append(kv[i + 1]);
        }
        return out.append("}").toString();
    }

    public static String arr(String... items) {
        StringBuilder out = new StringBuilder("[");
        for (int i = 0; i < items.length; i++) {
            if (i > 0) {
                out.append(",");
            }
            out.append(items[i]);
        }
        return out.append("]").toString();
    }
}

// ===== Message.java =====

public record Message(int id, String author, String body) {
}

// ===== Store.java =====

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * The model. Every method that touches the list is synchronized, because the
 * server is multi-threaded and a List is not.
 */
public final class Store {
    private final AtomicInteger next = new AtomicInteger(1);
    private final List<Message> messages = new ArrayList<>();
    private final Map<String, String> secrets = new ConcurrentHashMap<>();

    public Store() {
        secrets.put("ada", "lovelace");
        secrets.put("alan", "turing");
        messages.add(new Message(next.getAndIncrement(), "ada", "first post"));
        messages.add(new Message(next.getAndIncrement(), "alan", "second post"));
    }

    public synchronized Message add(String author, String body) {
        Message m = new Message(next.getAndIncrement(), author, body);
        messages.add(m);
        return m;
    }

    public synchronized List<Message> latest(int limit) {
        int from = Math.max(0, messages.size() - limit);
        return List.copyOf(messages.subList(from, messages.size()));
    }

    public synchronized List<Message> search(String term) {
        List<Message> hits = new ArrayList<>();
        for (Message m : messages) {
            if (m.body().contains(term) || m.author().contains(term)) {
                hits.add(m);
            }
        }
        return List.copyOf(hits);
    }

    public synchronized int size() {
        return messages.size();
    }

    public boolean check(String user, String secret) {
        return secrets.getOrDefault(user, "").equals(secret);
    }
}

// ===== Session.java =====

import java.security.SecureRandom;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Session ids come from SecureRandom and are never handed to the page that owns
 * them: the cookie is HttpOnly, so a stored script cannot read it.
 */
public final class Session {
    private static final SecureRandom RANDOM = new SecureRandom();

    private final Map<String, String> owners = new ConcurrentHashMap<>();

    public String issue(String user) {
        byte[] bytes = new byte[16];
        RANDOM.nextBytes(bytes);
        String id = hex(bytes);
        owners.put(id, user);
        return id;
    }

    public String user(String id) {
        return owners.get(id);
    }

    public void drop(String id) {
        owners.remove(id);
    }

    public int active() {
        return owners.size();
    }

    public static String cookie(String header, String name) {
        if (header == null) {
            return "";
        }
        for (String part : header.split(";")) {
            int eq = part.indexOf('=');
            if (eq > 0 && part.substring(0, eq).trim().equals(name)) {
                return part.substring(eq + 1).trim();
            }
        }
        return "";
    }

    public static String cookieHeader(String id) {
        return "sid=" + id + "; Path=/; HttpOnly; SameSite=Lax";
    }

    static String hex(byte[] bytes) {
        StringBuilder out = new StringBuilder();
        for (byte b : bytes) {
            String h = "0" + Integer.toHexString(b & 0xff);
            out.append(h.substring(h.length() - 2));
        }
        return out.toString();
    }
}

// ===== Page.java =====

import java.util.List;

/**
 * One escaper, used on every value that came from a user. There is no "trusted"
 * branch: a value that arrives in a request is untrusted until it has been
 * through here.
 */
public final class Page {
    private Page() {
    }

    public static String escape(String s) {
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '&' -> out.append("&amp;");
                case '<' -> out.append("&lt;");
                case '>' -> out.append("&gt;");
                case '"' -> out.append("&quot;");
                case '\'' -> out.append("&#39;");
                default -> out.append(c);
            }
        }
        return out.toString();
    }

    public static String index(List<Message> messages, String user) {
        StringBuilder body = new StringBuilder();
        body.append("<h1>bulletin ").append(Version.build()).append("</h1>\n");
        body.append("<p>signed in as ").append(escape(user)).append("</p>\n<ul>\n");
        for (Message m : messages) {
            body.append("<li><b>").append(escape(m.author())).append("</b> ")
                    .append(escape(m.body())).append("</li>\n");
        }
        body.append("</ul>\n");
        return "<!doctype html>\n<html><head><meta charset=\"utf-8\">"
                + "<title>bulletin</title></head><body>\n" + body + "</body></html>\n";
    }
}

// ===== Bulletin.java =====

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
```

```text
--- configuration ---
host = 127.0.0.1  (default)
maxBody = 4096  (default)
port = 8080  (default)
queue = 8  (flag)
threads = 4  (flag)
token = <redacted>  (default)

--- the service, driven end to end ---
GET    /health       -> 200 ok
GET    /api/messages -> 401 {"error":"unauthorized"}
POST   /login        -> 401 bad credentials
POST   /login        -> 200 welcome
session id length    : 32
session id is hex    : true
GET    /api/messages -> 200
well-formed envelope : true
  1  "ada"  "first post"
  2  "alan"  "second post"
POST   /api/messages -> 201 {"id":3,"author":"ada"}
GET    /             -> 200 html
script tags in html  : 0
escaped instead      : true
GET    /nope         -> 404 not found

sessions issued      : 1
messages stored      : 3
log lines            : 8
workers stopped      : true
```

Read that transcript once more before the prose, because it is the actual argument of this chapter: a
process that starts, answers eight requests across five routes, refuses what it should refuse, escapes
what it should escape, and stops. Everything below is an explanation of decisions already visible in
those forty lines.

## Seam one: configuration, and the secret that never prints

```sh run-project
cat > ShowConfig.java <<'EOF'
public class ShowConfig {
    public static void main(String[] args) {
        Config config = Config.defaults();
        System.out.println("--- defaults ---");
        for (String line : config.printed()) {
            System.out.println(line);
        }

        config.set("port", "9001", "flag");
        config.set("token", "s3cr3t", "flag");
        System.out.println("--- after two flags ---");
        for (String line : config.printed()) {
            System.out.println(line);
        }

        System.out.println("--- the secret is never in the printed form ---");
        System.out.println("contains s3cr3t : " + config.printed().toString().contains("s3cr3t"));

        System.out.println("--- an unknown key is refused at once ---");
        try {
            config.set("prot", "9001", "flag");
        } catch (IllegalArgumentException e) {
            System.out.println("rejected : " + e.getMessage());
        }

        System.out.println("--- and so is a value that cannot work ---");
        config.set("port", "70000", "flag");
        try {
            config.validate();
            System.out.println("accepted");
        } catch (IllegalArgumentException e) {
            System.out.println("rejected : " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out ShowConfig.java
java -cp out ShowConfig
```

```text
--- defaults ---
host = 127.0.0.1  (default)
maxBody = 4096  (default)
port = 8080  (default)
queue = 32  (default)
threads = 4  (default)
token = <redacted>  (default)
--- after two flags ---
host = 127.0.0.1  (default)
maxBody = 4096  (default)
port = 9001  (flag)
queue = 32  (default)
threads = 4  (default)
token = <redacted>  (flag)
--- the secret is never in the printed form ---
contains s3cr3t : false
--- an unknown key is refused at once ---
rejected : unknown key: prot
--- and so is a value that cannot work ---
rejected : port out of range: 70000
```

Three properties, all of them deliberate.

**Every value remembers where it came from.** `port = 9001 (flag)` is not decoration. When a service
behaves unexpectedly in a place you cannot attach a debugger to, the first question is always "what
made it choose that", and an answer that names the layer is worth ten answers that name the value.

**`printed()` cannot leak.** `token` is replaced at the point of printing, not at the point of logging,
so there is no call site that has to remember. Chapter 35's rule — a secret that can be printed will be
printed — is enforced by making the safe path the only path.

**Validation happens in one place, at startup.** `validate()` throws on a port out of range and on an
empty token, and `main` calls it before anything is bound. A configuration error discovered at startup
costs a restart; the same error discovered on the first request costs an incident. Note also that
`set` rejects an unknown key outright: `prot` instead of `port` is a typo that a `Map<String, String>`
would have silently accepted, and a silently accepted typo is a setting you believe you changed.

## Seam two: the model, and the threads that share it

```sh run-project
cat > StoreDemo.java <<'EOF'
import java.util.List;
import java.util.concurrent.CountDownLatch;

public class StoreDemo {
    public static void main(String[] args) throws Exception {
        Store store = new Store();
        System.out.println("seeded            : " + store.size());
        Message added = store.add("ada", "third post");
        System.out.println("added id          : " + added.id());
        System.out.println("latest(2)         : " + titles(store.latest(2)));
        System.out.println("search 'post'     : " + store.search("post").size());
        System.out.println("search 'zzz'      : " + store.search("zzz").size());
        System.out.println("check(ada, right) : " + store.check("ada", "lovelace"));
        System.out.println("check(ada, wrong) : " + store.check("ada", "wrong"));

        int threads = 8;
        CountDownLatch go = new CountDownLatch(1);
        CountDownLatch done = new CountDownLatch(threads);
        for (int i = 0; i < threads; i++) {
            final int n = i;
            Thread t = new Thread(() -> {
                await(go);
                store.add("user" + n, "message " + n);
                done.countDown();
            });
            t.start();
        }
        go.countDown();
        done.await();

        System.out.println();
        System.out.println("after 8 threads   : " + store.size());
        System.out.println("ids are unique    : " + unique(store.latest(100)));
        System.out.println("none were lost    : " + (store.size() == 11));
    }

    static String titles(List<Message> messages) {
        StringBuilder out = new StringBuilder();
        for (Message m : messages) {
            out.append(m.author()).append(":").append(m.body()).append(" ");
        }
        return out.toString().trim();
    }

    static boolean unique(List<Message> messages) {
        int seen = 0;
        for (Message m : messages) {
            for (Message other : messages) {
                if (other.id() == m.id()) {
                    seen++;
                }
            }
        }
        return seen == messages.size();
    }

    static void await(CountDownLatch latch) {
        try {
            latch.await();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out StoreDemo.java
java -cp out StoreDemo
```

```text
seeded            : 2
added id          : 3
latest(2)         : alan:second post ada:third post
search 'post'     : 3
search 'zzz'      : 0
check(ada, right) : true
check(ada, wrong) : false

after 8 threads   : 11
ids are unique    : true
none were lost    : true
```

The `Store` is `synchronized` on every method that touches the list, and that is the whole concurrency
story for the model. It is worth being precise about *why*, because "just use a synchronized list"
is the version of this advice that goes wrong.

Chapter 31's point was that a `List` is not thread-safe and that `synchronized` on each method buys you
two things: mutual exclusion, so two threads cannot interleave inside `add`, and a happens-before edge,
so a thread that calls `latest` after another thread's `add` returns is guaranteed to *see* the new
element. Without the second property the code would mostly work, and "mostly" is the expensive kind of
correct.

The eight-thread section is the part worth staring at. Eight threads add one message each and the store
ends with eleven: two seeded, one added directly, eight from the threads. Nothing was lost and no id
was reused, because `AtomicInteger.getAndIncrement()` is the one operation here that is atomic without
a lock. Compare that with `messages.size() + 1` as an id, which is the version of this code that loses
messages under exactly the load you will not be able to reproduce.

:::pitfall The id that is a size

`messages.size() + 1` looks like an id and is a race. Two threads that add at the same moment both read
`size() == 2`, both compute `3`, and both append a message with id `3`. Nothing throws, both messages
are stored, and the store now holds two rows that the API, the log and the client all treat as the same
object.

The reason it is worth naming is that the *symptom* is not a lost message. The list is `synchronized`,
so nothing is lost and the count is right -- what is wrong is that one id now refers to two messages,
and the damage shows up much later, in whatever deletes or edits by id. That is the expensive shape of
a concurrency bug: the write is where it happens, and the read is where it hurts.

Chapter 31's rule applies exactly. The operation that has to be atomic is *produce the next id*;
`AtomicInteger.getAndIncrement()` is that operation, and `size() + 1` is two operations wearing one
expression.

:::

## Seam three: two escapers, two contexts

```sh run-project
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
```

```text
raw          : a"b\c\nd\te
as json      : "a\"b\\c\nd\te"
round-trips  : true

html input   : <script>alert('x')</script>
html output  : &lt;script&gt;alert(&#39;x&#39;)&lt;/script&gt;
tag survives : false
quote gone   : true

a control character is escaped, not emitted
"bell\u0007"
```

JSON escaping and HTML escaping are **different functions**, and using one for the other is the bug.
`Json.escape` turns `"` into `\"` and a newline into `\n`; `Page.escape` turns `<` into `&lt;` and `"`
into `&quot;`. Neither output is safe in the other's context — a string that is perfectly valid inside a
JSON string is an XSS payload the moment it is concatenated into HTML, which is exactly what happens
when a client fetches `/api/messages` and drops `body` into `innerHTML`.

The rule that makes this tractable is that **escaping happens at the boundary, in one direction, with
one function per context.** `Page.index` escapes the author and the body on the way out, and nothing
else in the service escapes anything. `Store` holds the raw text. The JSON API holds the raw text and
escapes it for JSON. The HTML page holds the raw text and escapes it for HTML. Three contexts, three
escapers, zero "this value is trusted" branches — because a "trusted" branch is a value that stopped
being escaped the day somebody changed where it came from.

## Seam four: sessions, and what a cookie header actually is

```sh run-project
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
```

```text
--- reading a Cookie header ---
no header      : ''
one cookie     : abc123
several        : xyz
not present    : ''
a lookalike    : ''

--- writing one ---
header         : sid=deadbeef; Path=/; HttpOnly; SameSite=Lax
HttpOnly       : true

id length      : 32
id is hex      : true
resolves to    : ada
unknown id     : null
active         : 1
after logout   : 0
```

`Session.cookie` is twenty lines and it exists because parsing a cookie header is not `split("=")`.
The header is `a=1; sid=xyz; b=2`, which has semicolons, spaces, and other people's cookies in it; it
can be absent; and a naive `contains("sid")` would match `sidx=9`, which is how a session lookup
becomes a session *confusion*. The function returns `""` for "not present" rather than `null`, so the
caller cannot forget to check.

The response side is one line, and each attribute in it is doing a job:

- **`HttpOnly`** — the cookie is invisible to `document.cookie`, so a stored script cannot read the
  session id even if it runs. This is the single attribute that turns a stored XSS from "session
  theft" into "annoyance".
- **`SameSite=Lax`** — the cookie is not sent on cross-site subrequests, which is what stops a form on
  somebody else's page from riding your session.
- **`Path=/`** — one cookie for the whole site, rather than one per path, which is how you end up with
  four sessions for one user.

The ids come from `SecureRandom`, not from `Math.random()` and not from a counter. A session id that
can be guessed is not a session; Chapter 34's point was that a predictable id is a login waiting to
happen, and `SecureRandom` is the difference between "unguessable" and "un-guessed so far".

## Seam five: the pool behind the server

The server is created with an explicit pool rather than the default:

```java
this.workers = new ThreadPoolExecutor(
        config.number("threads"), config.number("threads"),
        0, TimeUnit.MILLISECONDS,
        new ArrayBlockingQueue<>(config.number("queue")),
        new ThreadPoolExecutor.AbortPolicy());
```

Four threads and a queue of eight means twelve requests in flight and the thirteenth refused. That is a
decision, and Chapter 30's argument was that a pool is a bound rather than an accelerator: what matters
is not how fast twelve requests are served but that the thirteenth gets a `503` in microseconds instead
of a timeout after ninety seconds. `Executors.newFixedThreadPool(4)` — the version everyone writes —
has an unbounded queue, so it never refuses anything and instead accumulates work it will never do
until the heap runs out.

`AbortPolicy` throws inside the server, which turns into a connection the server closes. In a real
service you would catch that at the edge and translate it into `503` with a `Retry-After`, because a
closed connection and a retryable error are not the same thing to a client — but even unhandled, it is
better than the alternative, because the process stays alive and the requests it *did* accept stay
fast.

## Seam six: the log, and the shutdown

```sh run-project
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
```

```text
requests served  : 6
messages stored  : 7
sessions active  : 1

--- every log line, in order ---
{"seq":0,"event":"POST /login","status":"200"}
{"seq":1,"event":"POST /api/messages","status":"201"}
{"seq":2,"event":"POST /api/messages","status":"201"}
{"seq":3,"event":"POST /api/messages","status":"201"}
{"seq":4,"event":"POST /api/messages","status":"201"}
{"seq":5,"event":"POST /api/messages","status":"201"}

workers stopped      : true
a stop that returns true is a stop that drained
```

Every request produces exactly one log line, written after the response is sent so the line can carry
the status code. The fields are the ones worth having: a sequence number, the method and path, and the
status. No timestamp, because a timestamp makes a transcript unreproducible and reproducibility is what
lets this chapter's transcript be checked rather than asserted. In a real service you would add one —
and a request id, which is the field that makes a log line joinable to the other service's log line
about the same request.

`stop()` is the other half. `server.stop(0)` stops accepting; `workers.shutdown()` lets what is queued
finish; `awaitTermination` waits; and **the return value is the point** — `true` means the workers
actually ended. Chapter 35's lesson was that a shutdown you do not verify is a shutdown you assume, and
the assumption fails in the one case that matters, which is a task that does not check
`isInterrupted()`.

## The acceptance test

```sh run-project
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
```

```text
[ok]   health answers without a session
[ok]   a read without a session is refused
[ok]   a read with a session is allowed
[ok]   a wrong password is refused
[ok]   an unknown path is a 404
[ok]   the page never emits a live script tag
[ok]   stored text is still readable once unescaped
workers stopped      : true
[ok]   the server shuts down and the workers end

checks failed : 0
```

This is the artefact that matters most, and it is eight lines of assertions. Note what it checks and
what it does not.

It checks **behaviour through the real interface**: a socket, an HTTP request, a status code. Not
`Store.add` in isolation — the whole path, including the router, the session lookup, the escaper and
the pool. A test that calls `Page.escape` directly proves the escaper works; a test that posts a script
tag and then asserts the rendered page has no live `<script` in it proves the *service* works, and it
keeps working when somebody adds a second place that renders messages.

It checks the **negative cases**, which are the ones that regress silently: a read without a session is
refused, a wrong password is refused, an unknown path is a 404. Every one of those was a bug in some
version of this service, and every one of them is invisible in a happy-path test.

And it checks that **the process can stop**, which is the assertion nobody writes and everybody needs.

:::scenario The stored XSS that passed code review
The service stores messages and renders them. A user posts a message whose body is a script tag. It is
stored verbatim, which is correct — the store should hold what was said. It is then rendered into the
index page, and the browser executes it. The attacker now has your users' session ids, and because the
cookie was not `HttpOnly`, they got them with one line of JavaScript.

Every layer behaved correctly. The store stored. The JSON API escaped for JSON and returned valid JSON.
The page rendered what it was given. The bug is not in any layer; it is in the assumption that a value
which was valid JSON is safe to concatenate into HTML.

```sh run-project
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
```

```text
what was posted : <script>alert(document.cookie)</script>

naive render    : <li><script>alert(document.cookie)</script></li>
escaped render  : <li>&lt;script&gt;alert(document.cookie)&lt;/script&gt;</li>

naive has a live tag : true
safe has a live tag  : false
safe still readable  : true

and the cookie is HttpOnly, so there is nothing to read:
sid=deadbeef; Path=/; HttpOnly; SameSite=Lax
```

The second line of defence is in the last line of that transcript: `HttpOnly` means the payload runs
and reads nothing. Defence in depth is not a slogan here — it is the difference between "an attacker
can post a pop-up" and "an attacker can be you".

:::solution
Four things, and the first one is the only one that actually fixes it.

1. **Escape at the boundary, in the rendering context.** `Page.escape` on every value that arrives
   from a request, applied in `Page.index` and nowhere else. Not at input time — escaping on the way in
   corrupts the data, breaks the JSON API, and means every future rendering context inherits an
   escaping decision made for a different one.
2. **One escaper per context, and never the other one.** HTML for HTML, JSON for JSON, and no
   `String.replace("<", "&lt;")` in a handler, because a partial escaper is the same bug with extra
   confidence.
3. **`HttpOnly` on the session cookie.** This does not prevent the XSS; it prevents the XSS from
   mattering. Set it, and then check it, with a test that asserts the header contains it — because it
   is one word in one string and it will be deleted by someone tidying up.
4. **A Content-Security-Policy header.** `Content-Security-Policy: default-src 'self'; script-src
   'self'` tells the browser not to execute inline scripts at all, which stops this entire class even
   when one escaping call is missed. It is the cheapest control in web security and it is almost never
   set.

The general lesson, stated once: **a value that is valid in one context is not safe in another, and
"valid" is a property of the encoding, not of the data.** There is no such thing as a string that is
safe to concatenate.
:::

## Shipping it

```sh run-project
jar --create --file bulletin.jar --main-class Bulletin -C out .
echo "--- what is in the jar ---"
jar --list --file bulletin.jar | sort
echo "--- what it needs from the JDK ---"
jdeps --print-module-deps bulletin.jar
echo "--- a runtime image containing exactly that ---"
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps bulletin.jar)" \
      --strip-debug --no-man-pages --output rt
echo "modules in the image : $(rt/bin/java --list-modules | grep -c .)"
echo "--- and the service runs from the image, with no JDK installed ---"
rt/bin/java -jar bulletin.jar | tail -3
```

```text
--- what is in the jar ---
Bulletin$Reply.class
Bulletin.class
Config.class
Json.class
Log.class
META-INF/
META-INF/MANIFEST.MF
Message.class
Page.class
Session.class
Store.class
Version.class
--- what it needs from the JDK ---
java.base,jdk.httpserver
--- a runtime image containing exactly that ---
modules in the image : 2
--- and the service runs from the image, with no JDK installed ---
messages stored      : 3
log lines            : 8
workers stopped      : true
```

The jar is nine classes and a manifest. `jdeps` reports the modules it needs — including
`jdk.httpserver`, which is the one you would have missed — and `jlink` builds an image with exactly
those, and the service runs from it. Chapter 38's rule applies unchanged: the module list is measured,
not remembered, and it is measured in CI on every build.

Notice what is *not* in the image: no `javac`, no debugger agent, no man pages. The thing you ship is
the thing that runs, and everything else is attack surface you are storing and patching for nothing.

## Milestone checklist

- [ ] **Config** — four layers with provenance, `printed()` that cannot leak the secret, `validate()` called before anything is bound, unknown keys rejected.
- [ ] **Model** — `synchronized` on every method that touches shared state, ids from an atomic counter, no lost updates under eight concurrent writers.
- [ ] **Pool** — explicit `ThreadPoolExecutor` with a bounded queue and a named rejection policy; never `newFixedThreadPool` with its unbounded queue.
- [ ] **Routing** — one table, a 404 for anything unknown, a 401 for anything unauthorised, and no route that returns a default.
- [ ] **Sessions** — ids from `SecureRandom`, cookie parsing that cannot be fooled by a lookalike name, `HttpOnly` and `SameSite` set.
- [ ] **Escaping** — one escaper per context, applied at the boundary, with no trusted branch.
- [ ] **Logging** — one JSON line per request, carrying method, path and status; a request id if there is more than one service.
- [ ] **Shutdown** — stop accepting, drain, wait, and return whether the workers actually ended.
- [ ] **Acceptance** — a test that drives the service over a socket and asserts the negative cases, not just the happy path.
- [ ] **Packaging** — the module list measured by `jdeps`, never typed; the image contains no compiler.

## Key takeaways

- A capstone is mostly seams: the router meeting the session store, the handler meeting the escaper, the server meeting the pool, the program meeting its configuration.
- Configuration with provenance answers the question you actually have in production, which is "what made it choose that".
- A secret is protected by making the safe path the only path — redact in `printed()`, not at each call site.
- Validate configuration at startup, where the cost of being wrong is a restart.
- `synchronized` buys mutual exclusion *and* the happens-before edge that makes a write visible; without the second, the code mostly works.
- Ids from an atomic counter, never from `size() + 1`, which loses messages under exactly the load you cannot reproduce.
- JSON escaping and HTML escaping are different functions, and each output is unsafe in the other's context.
- A bounded queue plus a named rejection policy means the thirteenth request gets refused in microseconds instead of timing out after ninety seconds.
- A shutdown you do not verify is a shutdown you assume; return whether the workers ended.
- An acceptance test that drives the service over a socket and asserts the negative cases is the artefact that keeps the service correct after you stop looking at it.

## What to do next

Three directions, in increasing order of ambition.

1. **Add a real database.** Chapters 32 and 33 built a small engine behind the JDBC interfaces;
   swapping `Store` for a JDBC-backed version is the natural next step, and it is the change that
   forces you to decide what happens when the database is slow.
2. **Add a second route that talks to something else.** A service that calls another service is where
   timeouts, retries and circuit breakers become real, and none of those can be learned from a service
   that only talks to itself.
3. **Put it in a container and run two of them.** Two instances behind a load balancer is the smallest
   deployment that forces the question of where sessions live — and the answer, a shared store, is why
   the session map in this chapter is the one piece you would replace first.
