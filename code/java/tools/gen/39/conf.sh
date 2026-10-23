cat > ShowConfig.java <<'EOF'
public class ShowConfig {
    public static void main(String[] args) {
        Config config = Config.defaults();
        System.out.println("--- defaults ---");
        for (String line : config.printed()) {
            System.out.println(line);
        }

        config.set("port", "9001", "flag");
        config.set("token", "s3cr3t", "flag");
        System.out.println("--- after two flags ---");
        for (String line : config.printed()) {
            System.out.println(line);
        }

        System.out.println("--- the secret is never in the printed form ---");
        System.out.println("contains s3cr3t : " + config.printed().toString().contains("s3cr3t"));

        System.out.println("--- an unknown key is refused at once ---");
        try {
            config.set("prot", "9001", "flag");
        } catch (IllegalArgumentException e) {
            System.out.println("rejected : " + e.getMessage());
        }

        System.out.println("--- and so is a value that cannot work ---");
        config.set("port", "70000", "flag");
        try {
            config.validate();
            System.out.println("accepted");
        } catch (IllegalArgumentException e) {
            System.out.println("rejected : " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out ShowConfig.java
java -cp out ShowConfig
