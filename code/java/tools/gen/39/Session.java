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
