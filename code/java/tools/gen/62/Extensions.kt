@file:JvmName("ExtensionsKt")

/**
 * Extension functions, and the machinery underneath them.
 *
 * An extension function looks like a method added to a class you do not own. It
 * is not. It is a **static method whose first parameter is the receiver**, which
 * is why the block ends by asking the JVM what it actually emitted: `label`,
 * `labelOr` and `shout` are ordinary static methods on `ExtensionsKt`, and
 * `"quiet".shout()` is a call that passes `"quiet"` as the first argument.
 *
 * That matters for three practical reasons. It is why an extension cannot see a
 * class's private members. It is why `this` inside one is not polymorphic -- a
 * member function with the same signature always wins. And it is why extensions
 * are how Kotlin retrofits an API it cannot edit: `shout` on `java.lang.String`
 * adds nothing to `String`, and a Java caller can reach it as
 * `ExtensionsKt.shout("quiet")` whenever it likes.
 */
data class Badge(val title: String, val points: Int)

fun Badge.label(): String = "$title ($points)"

fun Badge?.labelOr(fallback: String): String = this?.label() ?: fallback

fun String.shout(): String = uppercase() + "!"

fun main() {
    println("extension on a data class     : " + Badge("Scout", 3).label())
    println("extension on a nullable       : " + (null as Badge?).labelOr("none"))
    println("extension on java.lang.String : " + "quiet".shout())

    val generated = Class.forName("ExtensionsKt").declaredMethods
        .map { it.name }.filter { it != "main" }.sorted()
    println("the JVM sees them as:")
    generated.chunked(2).forEach { println("  " + it.joinToString(", ")) }
}
