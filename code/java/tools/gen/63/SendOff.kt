@file:JvmName("SendOffKt")

/**
 * The module closes where it opened: on a number the reader can check for
 * themselves rather than take on trust.
 *
 * Three facts, all stable on any machine. The class-file major version is fixed
 * by the target the compiler was asked for, not by the language that was written
 * -- which is the claim Chapter 60 opened with and this chapter signs off on. The
 * Java version is derived from it rather than printed, because
 * `System.getProperty("java.version")` would make this fence true only on the
 * machine that built the book. And the class holding a top-level function is an
 * ordinary subclass of `Object`, because that is all Kotlin's top-level functions
 * ever were.
 */
fun main() {
    val bytes = Class.forName("SendOffKt")
        .getResourceAsStream("/SendOffKt.class")!!.use { it.readBytes() }
    val major = ((bytes[6].toInt() and 0xFF) shl 8) or (bytes[7].toInt() and 0xFF)
    println("class-file major : $major")
    println("which is Java    : " + (major - 44))
    println("superclass       : " + Class.forName("SendOffKt").superclass.name)
}
