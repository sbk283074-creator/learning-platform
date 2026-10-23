@file:JvmName("GeneratedKt")

/**
 * What a data class actually generates, read back off the JVM.
 *
 * The claim under test is the one Chapter 60 made in a table row: a data class
 * generates what a record generates. The proof is not the source -- it is the
 * member list, which is the same list Chapter 16's record produced: accessors,
 * `componentN` for destructuring, `copy`, and the three `Object` methods. Kotlin
 * adds exactly one thing Java has no syntax for, `copy$default`, for the same
 * reason `greet$default` existed in Chapter 60.
 */
data class Badge(val title: String, val points: Int)

fun main() {
    val first = Badge("Scout", 3)
    println("toString   : " + first)
    println("equals     : " + (first == Badge("Scout", 3)))
    println("copy       : " + first.copy(points = 9))

    val (title, points) = first
    println("destructure: " + title + " / " + points)

    val generated = Badge::class.java.declaredMethods.map { it.name }.sorted()
    println("generated  :")
    generated.chunked(3).forEach { println("  " + it.joinToString(", ")) }
}
