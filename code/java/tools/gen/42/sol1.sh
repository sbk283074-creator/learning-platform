cat > Move.java <<'EOF'
public class Move {
    public static void main(String[] args) {
        Input input = new Input();
        int x = 0;
        input.press(Keys.RIGHT);
        for (int frame = 0; frame < 8; frame++) {
            if (frame == 5) {
                input.release(Keys.RIGHT);
            }
            if (input.isDown(Keys.RIGHT)) {
                x += 2;
            }
            System.out.println("frame " + frame + "  x " + x
                    + "  moving " + input.isDown(Keys.RIGHT));
            input.endFrame();
        }
        System.out.println("final x : " + x);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Move.java
java -cp out Move
