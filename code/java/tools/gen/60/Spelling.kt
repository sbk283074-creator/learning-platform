@file:JvmName("SpellingKt")

/**
 * The same program in Kotlin's spelling, with one addition: it asks the JVM what
 * the compiler actually emitted. `greet$default` is the interesting name -- a
 * synthetic method Kotlin generates to carry default arguments, because the JVM
 * has no notion of them. That is the whole point of this chapter in one line of
 * output: the convenience is a compiler trick, and the runtime is still the one
 * Chapter 49 taught.
 */
fun greet(name: String, greeting: String = "hello"): String = "$greeting, $name"

fun main() {
    var visits = 1
    visits += 1
    val name = "Scout"
    println(greet(name))
    println(greet(name, greeting = "welcome back"))
    println("visits            : $visits")
    println("class holding greet: ${Class.forName("SpellingKt").simpleName}")

    val generated = Class.forName("SpellingKt").declaredMethods
        .map { it.name }
        .filter { it.startsWith("greet") }
        .sorted()
    println("methods the JVM sees: ${generated.joinToString(", ")}")
}
