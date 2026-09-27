cat > Flicker.java <<'EOF'
public class Flicker {
    public static void main(String[] args) {
        Canvas front = new Canvas(6, 2);
        Canvas back = new Canvas(6, 2);

        System.out.println("--- frame 1, drawn straight to the front ---");
        System.out.println("after the background : " + draw1(front));
        System.out.println("after the player     : " + draw2(front));
        System.out.println("after the hud        : " + draw3(front));

        System.out.println();
        System.out.println("--- frame 2, drawn to a back buffer ---");
        System.out.println("after the background : " + draw1(back));
        System.out.println("after the player     : " + draw2(back));
        System.out.println("after the hud        : " + draw3(back));
        System.out.println("front is unchanged   : " + front.lit());
        swap(back, front);
        System.out.println("after the swap       : " + front.lit());

        System.out.println();
        System.out.println("three visible states became one");
    }

    static int draw1(Canvas c) {
        c.clear();
        c.rect(0, 0, 6, 1, 0x000044);
        return c.lit();
    }

    static int draw2(Canvas c) {
        c.rect(2, 0, 2, 2, 0xcc0000);
        return c.lit();
    }

    static int draw3(Canvas c) {
        c.rect(0, 1, 1, 1, 0xffffff);
        return c.lit();
    }

    static void swap(Canvas from, Canvas to) {
        for (int y = 0; y < from.height(); y++) {
            for (int x = 0; x < from.width(); x++) {
                to.set(x, y, from.get(x, y));
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Flicker.java
java -cp out Flicker
