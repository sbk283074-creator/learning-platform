import java.awt.image.BufferedImage;

/**
 * A pixel buffer you can assert on.
 *
 * Chapter 46's version used the clear colour as the sentinel for "nothing was
 * drawn here", which made black an undrawable colour. A game draws black, so this
 * one keeps a parallel `drawn` array instead: the sentinel is a fact about the
 * history of the pixel, not a value it happens to hold.
 */
public final class Canvas {
    private final BufferedImage image;
    private final boolean[] drawn;

    public Canvas(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        this.drawn = new boolean[width * height];
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public void clear() {
        for (int i = 0; i < drawn.length; i++) {
            drawn[i] = false;
            image.setRGB(i % width(), i / width(), 0);
        }
    }

    /** An axis-aligned rectangle, clipped to the canvas rather than refused. */
    public void rect(double x, double y, double w, double h, int colour) {
        int x0 = (int) Math.round(x);
        int y0 = (int) Math.round(y);
        int x1 = x0 + (int) Math.round(w);
        int y1 = y0 + (int) Math.round(h);
        for (int py = Math.max(0, y0); py < Math.min(height(), y1); py++) {
            for (int px = Math.max(0, x0); px < Math.min(width(), x1); px++) {
                image.setRGB(px, py, colour & 0xffffff);
                drawn[py * width() + px] = true;
            }
        }
    }

    /** The colour of a pixel, or -1 for outside the canvas. */
    public int get(int x, int y) {
        if (x < 0 || y < 0 || x >= width() || y >= height()) {
            return -1;
        }
        return image.getRGB(x, y) & 0xffffff;
    }

    public boolean wasDrawn(int x, int y) {
        return x >= 0 && y >= 0 && x < width() && y < height() && drawn[y * width() + x];
    }

    public int lit() {
        int n = 0;
        for (boolean pixel : drawn) {
            if (pixel) {
                n++;
            }
        }
        return n;
    }
}
