@file:JvmName("SameBytecodeKt")

/**
 * The claim this chapter opens with, measured rather than asserted: Kotlin does
 * not compile to something new. It compiles to a class file with the same major
 * version javac produces for `--release 21`, and the JVM that loads it cannot
 * tell which compiler wrote it.
 *
 * The program reads its own class file -- bytes 6 and 7 are the major version,
 * big-endian -- so the number in the transcript below is this file's, not a
 * constant somebody typed.
 *
 * `@file:JvmName` is here for a reason worth knowing: Kotlin does **not** require
 * a file to be named after the class it produces. A top-level `fun main` lands in
 * a class named after the *file*, which makes the class name depend on something
 * the source cannot see. The annotation pins it, so the name in `Class.forName`
 * below is true no matter what the file is called.
 */
fun main() {
    val bytes = Class.forName("SameBytecodeKt")
        .getResourceAsStream("/SameBytecodeKt.class")!!
        .use { it.readBytes() }
    val major = ((bytes[6].toInt() and 0xFF) shl 8) or (bytes[7].toInt() and 0xFF)
    println("class-file major : $major")
    // The class-file major version for Java N has been N + 44 since Java 1.1:
    // Java 8 is 52, Java 17 is 61, Java 21 is 65. Deriving the number instead of
    // printing System.getProperty("java.version") keeps this fence true on any
    // machine, which is the house rule for version-dependent output.
    println("which is Java    : " + (major - 44))
    println("superclass       : " + Class.forName("SameBytecodeKt").superclass.name)
}
