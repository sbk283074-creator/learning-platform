cat > Atlas.java <<'EOF'
import java.awt.image.BufferedImage;

public class Atlas {
    public static void main(String[] args) {
        int cell = 4;
        BufferedImage sheet = new BufferedImage(cell * 3, cell,
                BufferedImage.TYPE_INT_ARGB);
        for (int frame = 0; frame < 3; frame++) {
            for (int y = 0; y < cell; y++) {
                sheet.setRGB(frame * cell + y, y, 0xff0000ff);
            }
        }

        System.out.println("sheet     : " + sheet.getWidth() + "x" + sheet.getHeight());
        System.out.println("three cells of " + cell + "x" + cell);

        for (int frame = 0; frame < 3; frame++) {
            BufferedImage cellImage = sheet.getSubimage(frame * cell, 0, cell, cell);
            System.out.println("cell " + frame + "     : "
                    + cellImage.getWidth() + "x" + cellImage.getHeight()
                    + ", corner " + Canvas.hex(cellImage.getRGB(0, 0)));
        }

        System.out.println();
        BufferedImage shared = sheet.getSubimage(0, 0, cell, cell);
        shared.setRGB(0, 0, 0xff00ff00);
        System.out.println("a subimage shares pixels with the sheet");
        System.out.println("sheet corner : " + Canvas.hex(sheet.getRGB(0, 0)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Atlas.java
java -cp out Atlas
