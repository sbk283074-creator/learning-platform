import java.awt.image.BufferedImage;

/**
 * A sprite built from a text pattern and a palette, because this book has no image
 * assets and a sprite defined in the source can be read, diffed and asserted on.
 * '.' is transparent; any other character indexes the palette.
 */
public final class Sprite {
    private final BufferedImage image;

    private Sprite(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_ARGB);
    }

    public static Sprite of(String[] rows, int... palette) {
        Sprite sprite = new Sprite(rows[0].length(), rows.length);
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                char c = rows[y].charAt(x);
                if (c == '.') {
                    continue;
                }
                sprite.image.setRGB(x, y, palette[Character.digit(c, 10) - 1]);
            }
        }
        return sprite;
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public int at(int x, int y) {
        return image.getRGB(x, y);
    }

    public boolean opaque(int x, int y) {
        return (image.getRGB(x, y) >>> 24) == 0xff;
    }

    public int opaqueCount() {
        int n = 0;
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if (opaque(x, y)) {
                    n++;
                }
            }
        }
        return n;
    }

    /** Transparent pixels are not drawn at all, which is the whole point of alpha. */
    public void drawOnto(Canvas canvas, int left, int top) {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                int argb = image.getRGB(x, y);
                if ((argb >>> 24) != 0) {
                    canvas.set(left + x, top + y, argb);
                }
            }
        }
    }

    public BufferedImage image() {
        return image;
    }
}
