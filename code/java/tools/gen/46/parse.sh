cat > Parse.java <<'EOF'
public class Parse {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);

        System.out.println("lines in file : " + Runner.SAMPLE.strip().split("\n").length);
        System.out.println("map size      : " + level.map().width() + "x" + level.map().height());
        System.out.println("alphabet      : " + level.alphabet());
        System.out.println("spawns        : " + level.spawns().size());
        System.out.println();
        System.out.println("--- the same level, written in another alphabet ---");

        String other = String.join("\n",
                "o = 1",
                "X = 2",
                "w = 3",
                "D = 4",
                "p = player",
                "m = enemy",
                "map:",
                "XXXXXXXXXX",
                "XooooooooX",
                "XoowwwwooX",
                "XoowwwwooX",
                "XooopmoooX",
                "XXXXDXXXXX");
        Level.Loaded second = Level.parse(other);

        System.out.print(second.render());
        System.out.println("alphabet      : " + second.alphabet());
        System.out.println("same map?     : " + level.map().sameAs(second.map()));
        System.out.println("same spawns?  : " + level.spawns().equals(second.spawns()));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Parse.java
java -cp out Parse
