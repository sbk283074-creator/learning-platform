/**
 * The same contract, read from Kotlin, with no adapter and no wrapper.
 *
 * Four things happen here that a Java developer should notice, because each one
 * is a place the boundary has a shape:
 *
 *   * `Contract.Shape` is a Java sealed interface, and Kotlin's `when` is
 *     exhaustive over it -- the compiler knows the permitted subtypes from the
 *     Java class file alone.
 *   * `shape.radius` calls the record's `radius()` accessor. A record's accessor
 *     is not JavaBean-shaped, and Kotlin's property syntax lines up with it,
 *     which is why a Kotlin caller reads a record naturally.
 *   * `Contract.of(...)` is a Java static method, called like a top-level
 *     function. Java statics and Kotlin top-level functions are the same thing
 *     from the JVM's point of view.
 *   * `Optional` stays an `Optional`. Kotlin does not convert it to `String?` --
 *     `orElse` is a method call, and the result is only nullable because Kotlin
 *     marks platform types from Java as such.
 */
fun describe(shape: Contract.Shape): String = when (shape) {
    is Contract.Circle -> "round, r=${shape.radius}"
    is Contract.Square -> "square, s=${shape.side}"
}

fun main() {
    val shape = Contract.of("circle")
    println("kotlin when   : " + describe(shape))
    println("kotlin property: " + (shape as Contract.Circle).radius)
    println("kotlin toString: " + shape)
    println("java Optional : " + (Contract.find("nothing").orElse(null)?.let { describe(it) }
        ?: "absent"))
}
