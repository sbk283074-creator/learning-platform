public class Legend {
    /** A tile id, as the registry hands it out. */
    static int of(int id) {
        return id;
    }

    /** A legend line arrives as text; a tile id is a number. */
    static int idOf(String glyph) {
        return switch (glyph) {
            case "." -> 1;
            case "#" -> 2;
            case "~" -> 3;
            default -> of(glyph);
        };
    }
}
