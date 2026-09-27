cat > Clip.java <<'EOF'
public class Clip {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(6, 3);
        System.out.println("size          : " + canvas.width() + "x" + canvas.height());

        canvas.rect(4, 1, 10, 10, 0xffffff);
        System.out.println("lit, clipped  : " + canvas.lit());
        System.out.println("expected      : " + (2 * 2));
        for (String row : canvas.rows()) {
            System.out.println(row);
        }

        canvas.set(-3, -3, 0xffffff);
        canvas.set(60, 60, 0xffffff);
        System.out.println("lit, still    : " + canvas.lit());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Clip.java
java -cp out Clip
