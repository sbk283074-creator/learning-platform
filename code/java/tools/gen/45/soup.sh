cat > Soup.java <<'EOF'
public class Soup {
    public static void main(String[] args) {
        int[] combos = new int[5];
        int handlers = 0;
        for (int mask = 0; mask < 16; mask++) {
            combos[Integer.bitCount(mask)]++;
            handlers += Integer.bitCount(mask);
        }

        System.out.println("four flags give 16 combinations:");
        for (int n = 0; n <= 4; n++) {
            System.out.printf("  %d set -> %2d combination(s)%n", n, combos[n]);
        }

        System.out.println();
        System.out.println("  " + combos[1] + " of 16 is a state the game can be in");
        System.out.println("  " + (16 - combos[1]) + " of 16 is not, and no flag can say so");
        System.out.println("  " + (16 - combos[0] - combos[1]) + " of 16 runs two or more screens at once");

        System.out.println();
        System.out.println("across all 16 combinations " + handlers + " handlers run; only " + combos[1]
                + " of those runs is a real state");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Soup.java
java -cp out Soup
