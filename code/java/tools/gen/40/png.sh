cat > Png.java <<'EOF'
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

public class Png {
    public static void main(String[] args) throws Exception {
        Canvas canvas = new Canvas(6, 3);
        canvas.rect(1, 1, 2, 1, 0xff8800);

        File file = new File("frame.png");
        ImageIO.write(canvas.image(), "png", file);
        BufferedImage back = ImageIO.read(file);

        System.out.println("written      : " + file.getName());
        System.out.println("read back    : " + back.getWidth() + "x" + back.getHeight());
        System.out.println("same size    : "
                + (back.getWidth() == canvas.width()
                   && back.getHeight() == canvas.height()));

        boolean same = true;
        for (int y = 0; y < canvas.height(); y++) {
            for (int x = 0; x < canvas.width(); x++) {
                if (back.getRGB(x, y) != canvas.get(x, y)) {
                    same = false;
                }
            }
        }
        System.out.println("pixels equal : " + same);
        System.out.println("a pixel      : " + Canvas.hex(back.getRGB(1, 1)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Png.java
java -cp out Png
