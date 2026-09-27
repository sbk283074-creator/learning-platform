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
