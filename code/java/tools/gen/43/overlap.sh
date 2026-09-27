cat > Overlap.java <<'EOF'
public class Overlap {
    public static void main(String[] args) {
        Box a = new Box(2, 2, 3, 3);
        System.out.println("a is " + a + " to (" + a.right() + "," + a.bottom() + ")");
        System.out.println();

        Box[][] grid = {
                {new Box(5, 2, 3, 3), new Box(2, 5, 3, 3), new Box(5, 5, 3, 3)},
                {new Box(4, 2, 3, 3), new Box(2, 4, 3, 3), new Box(1, 1, 5, 5)},
        };
        String[] names = {"touching", "overlapping", "containing"};

        for (int row = 0; row < grid.length; row++) {
            for (int col = 0; col < grid[row].length; col++) {
                Box b = grid[row][col];
                System.out.println(names[col] + " " + b
                        + " -> overlaps " + a.overlaps(b)
                        + ", depth x " + a.overlapX(b)
                        + ", y " + a.overlapY(b));
            }
        }

        System.out.println();
        Box exact = new Box(2, 2, 3, 3);
        System.out.println("identical boxes overlap : " + a.overlaps(exact));
        System.out.println("a box overlaps itself   : " + a.overlaps(a));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Overlap.java
java -cp out Overlap
