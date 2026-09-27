cat > Buffering.java <<'EOF'
public class Buffering {
    public static void main(String[] args) {
        Canvas front = new Canvas(8, 3);
        Canvas back = new Canvas(8, 3);

        System.out.println("--- drawing in three parts ---");
        back.rect(0, 0, 3, 1, 0xff0000);
        System.out.println("front after part 1 : " + front.lit());
        back.rect(3, 1, 3, 1, 0x00ff00);
        System.out.println("front after part 2 : " + front.lit());
        back.rect(0, 2, 8, 1, 0x0000ff);
        System.out.println("front after part 3 : " + front.lit());
        System.out.println("back, unseen       : " + back.lit());

        present(back, front);
        System.out.println("front after present: " + front.lit());

        System.out.println();
        System.out.println("--- and the next frame starts from a clean back buffer ---");
        back.clear();
        System.out.println("back cleared       : " + back.lit());
        System.out.println("front, still whole : " + front.lit());
        back.rect(2, 1, 4, 1, 0xffffff);
        present(back, front);
        for (String row : front.rows()) {
            System.out.println(row);
        }
    }

    /** The swap. One copy, one moment, no intermediate state is ever visible. */
    static void present(Canvas from, Canvas to) {
        for (int y = 0; y < from.height(); y++) {
            for (int x = 0; x < from.width(); x++) {
                to.set(x, y, from.get(x, y));
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Buffering.java
java -cp out Buffering
