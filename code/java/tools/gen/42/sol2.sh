cat > Once.java <<'EOF'
public class Once {
    public static void main(String[] args) {
        Input input = new Input();
        int jumps = 0;

        for (int frame = 0; frame < 10; frame++) {
            if (frame == 2) {
                input.press(Keys.JUMP);
            }
            if (frame == 7) {
                input.release(Keys.JUMP);
            }
            if (frame == 8) {
                input.press(Keys.JUMP);
            }
            if (input.wasPressed(Keys.JUMP)) {
                jumps++;
            }
            input.endFrame();
        }
        System.out.println("frames simulated : 10");
        System.out.println("jumps            : " + jumps);
        System.out.println("the button was held for five frames");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Once.java
java -cp out Once
