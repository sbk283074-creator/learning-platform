import java.util.ArrayList;
import java.util.List;

public class Frames {
    public static void main(String[] args) {
        List frames = new ArrayList();
        frames.add("run");
        frames.add("jump");
        System.out.println("frames : " + frames.size());
        System.out.println("first  : " + frames.get(0));
    }
}
