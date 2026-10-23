cat > Sol4.java <<'EOF'
public class Sol4 {
    public static void main(String[] args) {
        int both = 0;
        int exactlyOne = 0;
        for (int mask = 0; mask < 16; mask++) {
            boolean paused = (mask & 4) != 0;
            boolean over = (mask & 8) != 0;
            if (paused && over) {
                both++;
            }
            if (Integer.bitCount(mask) == 1) {
                exactlyOne++;
            }
        }

        System.out.printf("  both paused and over set : %d of 16%n", both);
        System.out.printf("  exactly one flag set     : %d of 16%n", exactlyOne);

        System.out.println();
        System.out.println("the sealed version has no value for the first row: Paused holds a Playing,");
        System.out.println("and an Over is not a Playing, so Paused(Over) does not typecheck");
        System.out.println("a state you cannot write down is a bug you cannot ship");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol4.java
java -cp out Sol4
