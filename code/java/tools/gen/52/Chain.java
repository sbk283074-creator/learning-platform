import java.io.BufferedWriter;
import java.io.FilterWriter;
import java.io.IOException;
import java.io.StringWriter;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

/** The decorator pattern: java.io's own shape, and the two ways to write it wrong. */
public class Chain {

    /** A decorator that counts the payload -- but only on the paths it overrode. */
    static final class Counting extends FilterWriter {
        private int chars;

        Counting(Writer out) { super(out); }

        int chars() { return chars; }

        @Override public void write(int c) throws IOException { chars++; out.write(c); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            chars += len;
            out.write(buf, off, len);
        }
    }

    /** Intercepts one path into the interface. The other one goes straight past. */
    static final class Upper extends FilterWriter {
        Upper(Writer out) { super(out); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            out.write(new String(buf, off, len).toUpperCase(Locale.ROOT));
        }
    }

    /** The same decorator, with every path into the interface intercepted. */
    static final class UpperFixed extends FilterWriter {
        UpperFixed(Writer out) { super(out); }

        @Override public void write(char[] buf, int off, int len) throws IOException {
            out.write(new String(buf, off, len).toUpperCase(Locale.ROOT));
        }

        @Override public void write(String str, int off, int len) throws IOException {
            out.write(str.substring(off, off + len).toUpperCase(Locale.ROOT));
        }
    }

    /** A decorator that decided close() had nothing to do. */
    static final class Dropped extends FilterWriter {
        Dropped(Writer out) { super(out); }

        @Override public void close() { }
    }

    /** The same decorator, delegating close() by inheritance. */
    static final class Pass extends FilterWriter {
        Pass(Writer out) { super(out); }
    }

    static void run() throws IOException {
        Runner.section("decorator");

        StringWriter sink = new StringWriter();
        Counting counting = new Counting(sink);
        try (Writer w = counting) {
            w.write("decorator");
            w.write('!');
        }
        System.out.println("the sink received      : " + sink);
        System.out.println("the counter saw        : " + counting.chars()
                + " of " + sink.toString().length());

        StringWriter viaChars = new StringWriter();
        try (Writer w = new Upper(viaChars)) {
            w.write("shout".toCharArray());
        }
        System.out.println("via write(char[])      : " + viaChars);

        StringWriter viaString = new StringWriter();
        try (Writer w = new Upper(viaString)) {
            w.write("shout");
        }
        System.out.println("via write(String)      : " + viaString);

        StringWriter fixed = new StringWriter();
        try (Writer w = new UpperFixed(fixed)) {
            w.write("shout");
        }
        System.out.println("via write(String), fix : " + fixed);

        Path dir = Files.createTempDirectory("decorator");
        Path dropped = dir.resolve("dropped.txt");
        try (Writer w = new Dropped(new BufferedWriter(Files.newBufferedWriter(dropped)))) {
            w.write("hello, world");
        }
        Path passed = dir.resolve("passed.txt");
        try (Writer w = new Pass(new BufferedWriter(Files.newBufferedWriter(passed)))) {
            w.write("hello, world");
        }
        System.out.println("close() not delegated  : " + Files.size(dropped) + " bytes");
        System.out.println("close() delegated      : " + Files.size(passed) + " bytes");
    }
}
