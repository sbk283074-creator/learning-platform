/**
 * A functional interface of our own, so that the disassembly stays readable: a
 * JDK interface such as `IntUnaryOperator` produces descriptors four times as
 * long as the instructions they annotate, and the instruction is the point.
 *
 * Three lambdas that differ only in what they capture, so that the difference in
 * their bytecode is the whole lesson.
 */
public class Lambdas {
    interface Op {
        int apply(int n);
    }

    static Op doubler() {
        return n -> n * 2;
    }

    static Op addTo(int offset) {
        return n -> n + offset;
    }

    static Op compose(Op first, Op second) {
        return n -> second.apply(first.apply(n));
    }

    static int apply(Op op, int value) {
        return op.apply(value);
    }
}
