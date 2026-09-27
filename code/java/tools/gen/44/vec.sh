cat > Vectors.java <<'EOF'
public class Vectors {
    public static void main(String[] args) {
        Vec2 a = new Vec2(3, 4);
        Vec2 b = new Vec2(1, 2);

        System.out.println("a             : " + a);
        System.out.println("b             : " + b);
        System.out.println("a + b         : " + a.add(b));
        System.out.println("a - b         : " + a.sub(b));
        System.out.println("a * 2         : " + a.scale(2));
        System.out.println("a dot b       : " + Vec2.show(a.dot(b)));
        System.out.println("|a|           : " + Vec2.show(a.length()));
        System.out.println("a normalised  : " + a.normalized());
        System.out.println("|normalised|  : " + Vec2.show(a.normalized().length()));
        System.out.println("distance      : " + Vec2.show(a.distanceTo(b)));

        System.out.println();
        Vec2 zero = new Vec2(0, 0);
        System.out.println("zero, normalised : " + zero.normalized());
        System.out.println("a zero vector has no direction, so this is a decision");

        System.out.println();
        Vec2 fast = new Vec2(30, 40);
        System.out.println("fast          : " + fast + " speed " + Vec2.show(fast.length()));
        System.out.println("clamped to 10 : " + fast.clampedTo(10)
                + " speed " + Vec2.show(fast.clampedTo(10).length()));
        System.out.println("clamped to 100: " + fast.clampedTo(100));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Vectors.java
java -cp out Vectors
