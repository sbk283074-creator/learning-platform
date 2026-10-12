@file:JvmName("DefaultsKt")

/**
 * Exercise 2's solution, as a program rather than a fragment: it declares three
 * defaulted parameters and then asks the JVM what the compiler made of them.
 *
 * The prediction is the exercise. Java needs an overload ladder to express this
 * -- one method per combination of supplied arguments -- and Kotlin emits exactly
 * one extra method, `greet$default`, which carries a bitmask saying which
 * arguments the caller actually passed. One synthetic method covers every
 * combination, which is why the ladder disappears.
 */
fun greet(name: String, greeting: String = "hello", punct: String = "!"): String =
    "$greeting, $name$punct"

fun main() {
    println(greet("Scout"))
    println(greet("Scout", "welcome back"))
    println(greet("Scout", punct = "?"))
    val generated = Class.forName("DefaultsKt").declaredMethods
        .map { it.name }
        .filter { it.startsWith("greet") }
        .sorted()
    println("methods the JVM sees: ${generated.joinToString(", ")}")
}
