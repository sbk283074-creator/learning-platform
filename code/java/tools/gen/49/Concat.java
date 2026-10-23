public class Concat {
    static String one(String name, int count) {
        return name + " x" + count;
    }

    static String many(String[] names) {
        String out = "";
        for (String name : names) {
            out += name;
        }
        return out;
    }
}
