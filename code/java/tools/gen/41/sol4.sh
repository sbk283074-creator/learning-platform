cat > Sheet.java <<'EOF'
import java.awt.image.BufferedImage;

public class Sheet {
    public static void main(String[] args) {
        int cell = 4;
        BufferedImage sheet = new BufferedImage(cell * 4, cell,
                BufferedImage.TYPE_INT_ARGB);
        for (int frame = 0; frame < 4; frame++) {
            sheet.setRGB(frame * cell + frame, frame, 0xff00ff00);
        }
        System.out.println("sheet : " + sheet.getWidth() + "x" + sheet.getHeight());

        for (int frame = 0; frame < 4; frame++) {
            BufferedImage one = sheet.getSubimage(frame * cell, 0, cell, cell);
            System.out.println("frame " + frame + " : " + one.getWidth()
                    + "x" + one.getHeight());
        }
        System.out.println();
        System.out.println("the last frame is not clipped, because the maths is exact");
        System.out.println("cells * cell = " + (4 * cell) + ", width = " + sheet.getWidth());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sheet.java
java -cp out Sheet
