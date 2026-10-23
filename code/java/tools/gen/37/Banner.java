public final class Banner {
    private Banner() {
    }

    public static String text() {
        return "bulletin " + Version.build();
    }
}
