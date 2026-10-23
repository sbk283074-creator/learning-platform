cat > RoundTrip.java <<'EOF'
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

public class RoundTrip {
    public static void main(String[] args) throws Exception {
        Canvas canvas = new Canvas(8, 4);
        canvas.rect(2, 1, 3, 2, 0x123456);
        canvas.set(7, 3, 0xabcdef);

        File file = new File("shot.png");
        ImageIO.write(canvas.image(), "png", file);
        BufferedImage back = ImageIO.read(file);

        int same = 0;
        for (int y = 0; y < canvas.height(); y++) {
            for (int x = 0; x < canvas.width(); x++) {
                if (back.getRGB(x, y) == canvas.get(x, y)) {
                    same++;
                }
            }
        }
        System.out.println("pixels        : " + (canvas.width() * canvas.height()));
        System.out.println("identical     : " + same);
        System.out.println("round-tripped : " + (same == canvas.width() * canvas.height()));
        System.out.println("corner pixel  : " + Canvas.hex(back.getRGB(7, 3)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out RoundTrip.java
java -cp out RoundTrip
