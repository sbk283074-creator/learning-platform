/**
 * The first thing Kotlin refuses that Java allows: reassigning a `val`.
 *
 * This is the chapter's `bad` block, so the point is the diagnostic. Kotlin's
 * message names the keyword and the line, and it arrives before the program ever
 * runs -- which is the trade the language is making everywhere: a class of
 * mistake moves from runtime to compile time, and the compiler's vocabulary is
 * the price.
 */
fun main() {
    val title = "Scout"
    title = "Ranger"
    println(title)
}
