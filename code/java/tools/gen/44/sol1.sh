cat > Aim.java <<'EOF'
public class Aim {
    public static void main(String[] args) {
        Vec2 from = new Vec2(2, 3);
        Vec2 to = new Vec2(8, 7);

        Vec2 direction = to.sub(from);
        System.out.println("from      : " + from);
        System.out.println("to        : " + to);
        System.out.println("direction : " + direction);
        System.out.println("distance  : " + Vec2.show(direction.length()));
        System.out.println("unit      : " + direction.normalized());
        System.out.println("|unit|    : " + Vec2.show(direction.normalized().length()));
        System.out.println("at speed 6: " + direction.normalized().scale(6));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Aim.java
java -cp out Aim
