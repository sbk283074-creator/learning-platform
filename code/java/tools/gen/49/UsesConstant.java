public class UsesConstant {
    static int limit() {
        return Constant.LIMIT;
    }

    public static void main(String[] args) {
        System.out.println("the caller prints " + limit());
    }
}
