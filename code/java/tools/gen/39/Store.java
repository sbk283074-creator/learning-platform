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
