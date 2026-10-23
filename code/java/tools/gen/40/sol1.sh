cat > Draw.java <<'EOF'
public class Draw {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(20, 5);
        canvas.rect(3, 1, 6, 2, 0x0000ff);
        canvas.rect(12, 2, 3, 3, 0x00ff00);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit pixels : " + canvas.lit());
        System.out.println("colour     : " + Canvas.hex(canvas.get(4, 2)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Draw.java
java -cp out Draw
