/**
 * The mistake a Java developer makes on their first Kotlin module: write a
 * `public` function -- which is what Kotlin gives you when you write no modifier
 * at all -- that takes a type the Java side left package-private.
 *
 * Java calls `Hidden.Shape` "package-private". Kotlin calls it
 * `public/*package*/`, and refuses to let a `public` function expose it, because
 * a `public` Kotlin function is visible to callers that cannot name its
 * parameter type. The fix is not in this file. It is to add `public` to the Java
 * type, which is a one-word change in a different language.
 */
fun describe(shape: Hidden.Shape): String = shape.toString()
