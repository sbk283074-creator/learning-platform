/**
 * A dense grid of tile ids. Dense is the point: a level is a rectangle, so "what is at
 * (x, y)" is an array index and never a search. Outside the grid is wall, which is the
 * same rule Chapter 43 used -- now expressed as a tile id rather than a special case.
 */
public final class Tilemap {
    private final int width;
    private final int height;
    private final int[] cells;

    public Tilemap(int width, int height) {
        if (width <= 0 || height <= 0) {
            throw new IllegalArgumentException(
                    "a map needs a positive size, got " + width + "x" + height);
        }
        this.width = width;
        this.height = height;
        this.cells = new int[width * height];
    }

    public int width() {
        return width;
    }

    public int height() {
        return height;
    }

    public boolean inside(int x, int y) {
        return x >= 0 && y >= 0 && x < width && y < height;
    }

    public int at(int x, int y) {
        return inside(x, y) ? cells[y * width + x] : Tiles.WALL;
    }

    public void set(int x, int y, int id) {
        if (!inside(x, y)) {
            throw new IndexOutOfBoundsException(
                    "(" + x + ", " + y + ") is outside " + width + "x" + height);
        }
        cells[y * width + x] = id;
    }

    public boolean solidAt(int x, int y) {
        return Tiles.solid(at(x, y));
    }

    public int count(int id) {
        int n = 0;
        for (int cell : cells) {
            if (cell == id) {
                n++;
            }
        }
        return n;
    }

    /** Two maps are the same level when every cell agrees -- whatever alphabet wrote them. */
    public boolean sameAs(Tilemap other) {
        if (width != other.width || height != other.height) {
            return false;
        }
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (at(x, y) != other.at(x, y)) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Every tile the camera could touch, counted the naive way. */
    public int visibleTo(Camera camera) {
        int n = 0;
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (camera.shows(x, y)) {
                    n++;
                }
            }
        }
        return n;
    }

    /** The same number, counted by walking only the rectangle. */
    public int drawn(Camera camera) {
        int x0 = Math.max(0, camera.x());
        int y0 = Math.max(0, camera.y());
        int x1 = Math.min(width, camera.right());
        int y1 = Math.min(height, camera.bottom());
        return Math.max(0, x1 - x0) * Math.max(0, y1 - y0);
    }

    /** Draw only what the camera can see, at `scale` pixels per tile. */
    public void draw(Canvas canvas, Camera camera, int scale) {
        for (int y = Math.max(0, camera.y()); y < Math.min(height, camera.bottom()); y++) {
            for (int x = Math.max(0, camera.x()); x < Math.min(width, camera.right()); x++) {
                canvas.rect((x - camera.x()) * scale, (y - camera.y()) * scale,
                        scale, scale, Tiles.colour(at(x, y)));
            }
        }
    }
}
