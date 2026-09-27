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
