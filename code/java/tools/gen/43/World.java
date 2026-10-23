/**
 * A tile grid. Out of bounds is solid, which is the cheap way to stop a player
 * walking off the edge of the map and into whatever is at index -1.
 */
public final class World {
    private final boolean[][] solid;

    private World(boolean[][] solid) {
        this.solid = solid;
    }

    public static World of(String... rows) {
        boolean[][] grid = new boolean[rows.length][rows[0].length()];
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                grid[y][x] = rows[y].charAt(x) == '#';
            }
        }
        return new World(grid);
    }

    public int width() {
        return solid[0].length;
    }

    public int height() {
        return solid.length;
    }

    public boolean solidAt(int x, int y) {
        if (x < 0 || y < 0 || x >= width() || y >= height()) {
            return true;
        }
        return solid[y][x];
    }

    public boolean hits(Box box) {
        for (int y = box.y(); y < box.bottom(); y++) {
            for (int x = box.x(); x < box.right(); x++) {
                if (solidAt(x, y)) {
                    return true;
                }
            }
        }
        return false;
    }

    /** One unit at a time, so nothing can pass through a one-unit wall. */
    public int moveX(Box box, int dx) {
        int step = Integer.signum(dx);
        int moved = 0;
        for (int i = 0; i < Math.abs(dx); i++) {
            box.moveTo(box.x() + step, box.y());
            if (hits(box)) {
                box.moveTo(box.x() - step, box.y());
                return moved;
            }
            moved += step;
        }
        return moved;
    }

    public int moveY(Box box, int dy) {
        int step = Integer.signum(dy);
        int moved = 0;
        for (int i = 0; i < Math.abs(dy); i++) {
            box.moveTo(box.x(), box.y() + step);
            if (hits(box)) {
                box.moveTo(box.x(), box.y() - step);
                return moved;
            }
            moved += step;
        }
        return moved;
    }

    public boolean onGround(Box box) {
        box.moveTo(box.x(), box.y() + 1);
        boolean resting = hits(box);
        box.moveTo(box.x(), box.y() - 1);
        return resting;
    }

    public void draw(Canvas canvas, Box box) {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if (solidAt(x, y)) {
                    canvas.set(x, y, 0x444444);
                }
            }
        }
        canvas.rect(box.x(), box.y(), box.w(), box.h(), 0xffcc00);
    }
}
