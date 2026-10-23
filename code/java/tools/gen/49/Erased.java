import java.util.List;

/**
 * Two methods whose parameter types are different in the source and identical in
 * the class file, and one loop that has to put a cast back where the type
 * argument used to be.
 */
public class Erased {
    static String firstString(List<String> items) {
        return items.get(0);
    }

    static Integer firstInteger(List<Integer> items) {
        return items.get(0);
    }

    static int totalLength(List<String> items) {
        int total = 0;
        for (String item : items) {
            total += item.length();
        }
        return total;
    }
}
