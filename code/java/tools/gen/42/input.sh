cat > Edge.java <<'EOF'
public class Edge {
    public static void main(String[] args) {
        Input input = new Input();

        System.out.println("--- press, hold, release ---");
        for (int frame = 0; frame < 6; frame++) {
            if (frame == 1) {
                input.press(Keys.JUMP);
            }
            if (frame == 4) {
                input.release(Keys.JUMP);
            }
            System.out.println("frame " + frame
                    + "  isDown " + input.isDown(Keys.JUMP)
                    + "  wasPressed " + input.wasPressed(Keys.JUMP)
                    + "  wasReleased " + input.wasReleased(Keys.JUMP));
            input.endFrame();
        }

        System.out.println();
        System.out.println("--- two keys at once ---");
        input.press(Keys.RIGHT);
        input.press(Keys.JUMP);
        System.out.println("held : " + input.held());
        input.release(Keys.JUMP);
        System.out.println("held : " + input.held());
        input.endFrame();
        input.release(Keys.RIGHT);
        System.out.println("held : " + input.held());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Edge.java
java -cp out Edge
