cat > Make.java <<'EOF'
public class Make {
    public static void main(String[] args) {
        Sprite ghost = Sprite.of(
                new String[]{"..1..", ".111.", "11111", "1...1"},
                0xff8833bb);
        System.out.println("size        : " + ghost.width() + "x" + ghost.height());
        System.out.println("opaque      : " + ghost.opaqueCount());
        System.out.println("transparent : " + (ghost.width() * ghost.height()
                - ghost.opaqueCount()));

        Canvas canvas = new Canvas(8, 5);
        ghost.drawOnto(canvas, 1, 0);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit on the canvas : " + canvas.lit());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Make.java
java -cp out Make
