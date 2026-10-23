/**
 * Names, not key codes. The game asks "is the player jumping", never "is key 32
 * down" -- so rebinding is a change to one map and not a change to the game.
 */
public final class Keys {
    public static final String LEFT = "left";
    public static final String RIGHT = "right";
    public static final String JUMP = "jump";
    public static final String QUIT = "quit";

    private Keys() {
    }

    public static String fromCode(int code) {
        return switch (code) {
            case 37 -> LEFT;
            case 39 -> RIGHT;
            case 32 -> JUMP;
            case 27 -> QUIT;
            default -> "";
        };
    }
}
