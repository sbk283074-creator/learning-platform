public class Runner {

    static void section(String name) {
        System.out.println();
        System.out.println("== " + name + " ==");
    }

    public static void main(String[] args) throws Exception {
        String which = args.length == 0 ? "strategy" : args[0];
        switch (which) {
            case "strategy" -> Discount.run();
            case "legacy" -> Kinds.run();
            case "decorator" -> Chain.run();
            case "builder" -> Query.demo();
            case "template" -> Rows.demo();
            case "visitor" -> Faces.demo();
            case "singleton" -> Singles.run();
            case "scenario" -> Discount.scenario();
            default -> System.out.println("unknown section: " + which);
        }
    }
}
