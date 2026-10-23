import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;

/** Three ways to write a singleton, and the one property that tells them apart. */
public class Singles {

    enum Config {
        INSTANCE;
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
    }

    static final class Plain implements Serializable {
        private static final long serialVersionUID = 1L;
        static final Plain INSTANCE = new Plain();
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
    }

    static final class Guarded implements Serializable {
        private static final long serialVersionUID = 1L;
        static final Guarded INSTANCE = new Guarded();
        private int limit = 10;
        int limit() { return limit; }
        void limit(int n) { this.limit = n; }
        private Object readResolve() { return INSTANCE; }
    }

    static final class Holder {
        private static final Holder INSTANCE = new Holder();
        private int limit = 10;
        int limit() { return limit; }
    }

    static Object roundTrip(Object value) throws Exception {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ObjectOutputStream out = new ObjectOutputStream(bytes)) {
            out.writeObject(value);
        }
        try (ObjectInputStream in =
                     new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
            return in.readObject();
        }
    }

    static void run() throws Exception {
        Runner.section("singleton");
        System.out.println("enum         survives a round trip : "
                + (roundTrip(Config.INSTANCE) == Config.INSTANCE));
        System.out.println("plain class  survives a round trip : "
                + (roundTrip(Plain.INSTANCE) == Plain.INSTANCE));
        System.out.println("readResolve  survives a round trip : "
                + (roundTrip(Guarded.INSTANCE) == Guarded.INSTANCE));

        Config enumCopy = (Config) roundTrip(Config.INSTANCE);
        Plain plainCopy = (Plain) roundTrip(Plain.INSTANCE);
        Config.INSTANCE.limit(99);
        Plain.INSTANCE.limit(99);
        System.out.println("the enum's copy carries the change  : " + enumCopy.limit());
        System.out.println("the class's copy has its own state  : " + plainCopy.limit());
        System.out.println("the holder is still one object      : "
                + (Holder.INSTANCE == Holder.INSTANCE));
    }
}
