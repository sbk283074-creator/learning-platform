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
