cat > Steps.java <<'EOF'
public class Steps {
    public static void main(String[] args) {
        for (long frame : new long[]{8, 16, 33, 50, 100}) {
            Loop loop = new Loop();
            int ran = loop.advance(frame, 4);
            System.out.println(frame + " ms -> " + ran + " step(s), "
                    + loop.alphaPercent() + "% into the next");
        }
        System.out.println();
        Loop loop = new Loop();
        int total = 0;
        for (int frame = 0; frame < 60; frame++) {
            total += loop.advance(16, 4);
        }
        System.out.println("sixty 16 ms frames gave " + total + " steps");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Steps.java
java -cp out Steps
