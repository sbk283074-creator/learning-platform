cat > Test.java <<'EOF'
public class Test {
    public static void main(String[] args) {
        Box player = new Box(3, 3, 2, 2);
        Box[] others = {
                new Box(5, 3, 2, 2),
                new Box(4, 3, 2, 2),
                new Box(3, 5, 2, 2),
                new Box(0, 0, 2, 2),
        };
        String[] labels = {"touching on x", "overlapping by 1", "touching on y", "far away"};
        for (int i = 0; i < others.length; i++) {
            System.out.println(labels[i] + " " + others[i]
                    + " -> " + player.overlaps(others[i]));
        }
        System.out.println("is it on the floor : " + player.overlaps(others[2]));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Test.java
java -cp out Test
