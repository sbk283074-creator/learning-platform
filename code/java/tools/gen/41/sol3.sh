cat > Blend.java <<'EOF'
import java.awt.AlphaComposite;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;

public class Blend {
    public static void main(String[] args) {
        BufferedImage image = new BufferedImage(4, 1, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = image.createGraphics();

        g.setColor(new Color(0x000000));
        g.fillRect(0, 0, 4, 1);

        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.25f));
        g.setColor(new Color(0xffffff));
        g.fillRect(0, 0, 4, 1);
        System.out.println("one pass at 25% : " + show(image.getRGB(0, 0)));

        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.25f));
        g.fillRect(0, 0, 4, 1);
        System.out.println("two passes      : " + show(image.getRGB(0, 0)));
        System.out.println("0.25 then 0.25 is not 0.5");
        g.dispose();
    }

    static String show(int argb) {
        String hex = "00000000" + Integer.toHexString(argb);
        return "0x" + hex.substring(hex.length() - 8);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Blend.java
java -cp out Blend
