cat > Pixels.java <<'EOF'
public class Pixels {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(8, 4);
        System.out.println("fresh canvas, lit : " + canvas.lit());
        System.out.println("colour of (0,0)   : " + Canvas.hex(canvas.get(0, 0)));

        canvas.rect(2, 1, 3, 2, 0x00ff00);
        System.out.println("after a rect      : " + canvas.lit());
        System.out.println("colour inside     : " + Canvas.hex(canvas.get(3, 2)));
        System.out.println("colour outside    : " + Canvas.hex(canvas.get(6, 3)));

        System.out.println();
        System.out.println("--- drawing off the edge is not an error ---");
        canvas.rect(6, 3, 8, 8, 0xff0000);
        System.out.println("lit after         : " + canvas.lit());
        System.out.println("clipped, not wrapped");

        canvas.set(-1, -1, 0xffffff);
        canvas.set(99, 99, 0xffffff);
        System.out.println("still             : " + canvas.lit());

        System.out.println();
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Pixels.java
java -cp out Pixels
