import java.awt.image.BufferedImage;
import java.util.ArrayList;
import java.util.List;

/**
 * The screen. A real BufferedImage, so it can be written to a PNG, read back,
 * and asserted on -- and it never needs a window to exist.
 */
public final class Canvas {
    /** The colour of a cleared pixel. Anything else counts as drawn. */
    private static final int CLEAR = 0x000000;

    private final BufferedImage image;

    public Canvas(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public void clear() {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                image.setRGB(x, y, 0);
            }
        }
    }

    /** Clipped: drawing off the edge is not an error, it is every frame. */
    public void set(int x, int y, int rgb) {
        if (x >= 0 && y >= 0 && x < width() && y < height()) {
            image.setRGB(x, y, rgb);
        }
    }

    public int get(int x, int y) {
        return image.getRGB(x, y);
    }

    public void rect(int x, int y, int w, int h, int rgb) {
        for (int row = y; row < y + h; row++) {
            for (int col = x; col < x + w; col++) {
                set(col, row, rgb);
            }
        }
    }

    /**
     * How many pixels differ from the clear colour. Not "how many are non-zero":
     * TYPE_INT_RGB has no alpha channel, so getRGB hands back 0xff000000 for a pixel
     * that was never drawn, and the raw int is therefore never zero.
     */
    public int lit() {
        int n = 0;
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if ((image.getRGB(x, y) & 0xffffff) != CLEAR) {
                    n++;
                }
            }
        }
        return n;
    }

    /** Hex, because "why is that pixel the wrong colour" is a hex question. */
    public static String hex(int rgb) {
        String h = "0000000" + Integer.toHexString(rgb & 0xffffff);
        return "0x" + h.substring(h.length() - 6);
    }

    /** The image as text: '#' where a pixel is lit, '.' where it is not. */
    public List<String> rows() {
        List<String> out = new ArrayList<>();
        for (int y = 0; y < height(); y++) {
            StringBuilder row = new StringBuilder();
            for (int x = 0; x < width(); x++) {
                row.append((image.getRGB(x, y) & 0xffffff) != CLEAR ? '#' : '.');
            }
            out.add(row.toString());
        }
        return out;
    }

    public BufferedImage image() {
        return image;
    }
}
