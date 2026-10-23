public class Unreachable {
    public static void main(String[] args) {
        boolean hit = args.length > 0;
        System.out.println("checked for a collision");
        return;
        System.out.println("resolve it: " + hit);
    }
}
