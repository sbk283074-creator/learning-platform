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
