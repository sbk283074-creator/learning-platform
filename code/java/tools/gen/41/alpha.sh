cat > Alpha.java <<'EOF'
import java.awt.AlphaComposite;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;

public class Alpha {
    public static void main(String[] args) {
        BufferedImage rgb = new BufferedImage(2, 1, BufferedImage.TYPE_INT_RGB);
        BufferedImage argb = new BufferedImage(2, 1, BufferedImage.TYPE_INT_ARGB);

        int half = 0x80ff0000;
        rgb.setRGB(0, 0, half);
        argb.setRGB(0, 0, half);

        System.out.println("wrote            : 0x80ff0000");
        System.out.println("from TYPE_INT_RGB  : " + show(rgb.getRGB(0, 0)));
        System.out.println("from TYPE_INT_ARGB : " + show(argb.getRGB(0, 0)));
        System.out.println("the RGB image threw the alpha away");

        System.out.println();
        BufferedImage sheet = new BufferedImage(4, 1, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = sheet.createGraphics();
        g.setColor(new java.awt.Color(0x0000ff));
        g.fillRect(0, 0, 4, 1);
        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.5f));
        g.setColor(new java.awt.Color(0xff0000));
        g.fillRect(0, 0, 4, 1);
        g.dispose();
        System.out.println("blue, then red at 50% : " + show(sheet.getRGB(0, 0)));
        System.out.println("alpha channel         : "
                + (sheet.getRGB(0, 0) >>> 24));
    }

    static String show(int argb) {
        String hex = "00000000" + Integer.toHexString(argb);
        return "0x" + hex.substring(hex.length() - 8);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Alpha.java
java -cp out Alpha
