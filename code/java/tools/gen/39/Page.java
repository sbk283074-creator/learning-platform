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
