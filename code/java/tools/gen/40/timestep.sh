cat > Timestep.java <<'EOF'
public class Timestep {
    private static final int WALL = 8;

    public static void main(String[] args) {
        System.out.println("--- one second, variable timestep: updates == frames ---");
        for (int fps : new int[]{100, 50, 25, 10}) {
            System.out.println(String.format("%4d fps : %3d update(s)",
                    fps, updates(fps)));
        }
        System.out.println("the simulation ran a different number of times");

        System.out.println();
        System.out.println("--- the same second, fixed timestep ---");
        for (int fps : new int[]{100, 50, 25, 10}) {
            Loop loop = new Loop();
            int frames = fps;
            long frameMs = 1000L / fps;
            for (int f = 0; f < frames; f++) {
                loop.advance(frameMs, 40);
            }
            System.out.println(String.format("%4d fps : %3d update(s)",
                    fps, loop.steps()));
        }
        System.out.println("the simulation ran the same number of times");

        System.out.println();
        System.out.println("--- tunnelling: at 10 fps the ball is never in the wall ---");
        System.out.println("wall at x = " + WALL);
        System.out.println("variable, 10 fps : " + variable(10));
        System.out.println("fixed,    10 fps : " + fixed(10));

        System.out.println();
        System.out.println("--- and the guard, without which one slow frame is fatal ---");
        Loop capped = new Loop();
        System.out.println("500 ms, cap of  5 : " + capped.advance(500, 5) + " steps");
        Loop roomy = new Loop();
        System.out.println("500 ms, cap of 40 : " + roomy.advance(500, 40) + " steps");
    }

    static int updates(int fps) {
        return fps;
    }

    /** One second at `fps`, moving 60 px per second, scaled by the frame time. */
    static String variable(int fps) {
        int step = 60 / fps;
        int x = 5;
        for (int frame = 0; frame < fps; frame++) {
            x += step;
            if (x == WALL) {
                return "hit the wall at x=" + x;
            }
        }
        return "passed through to x=" + x;
    }

    /** The same second, but the step is one pixel because the timestep is fixed. */
    static String fixed(int fps) {
        Loop loop = new Loop();
        long frameMs = 1000L / fps;
        int x = 5;
        for (int frame = 0; frame < fps; frame++) {
            for (int s = 0; s < loop.advance(frameMs, 40); s++) {
                x += 1;
                if (x == WALL) {
                    return "hit the wall at x=" + x;
                }
            }
        }
        return "passed through to x=" + x;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Timestep.java
java -cp out Timestep
