@file:JvmName("SizesKt")

/**
 * Exercise 4's solution. Java reaches a top-level Kotlin function as a static
 * method on the class the file produces, so the name `SizesKt` below is the name
 * Java must write -- and `@file:JvmName` is what makes it stable.
 *
 * The Java side is three lines and needs one classpath entry:
 *
 *     System.out.println(SizesKt.size(List.of("a", "b", "c")));
 *     // javac -cp kotlin-stdlib.jar ...
 *
 * The stdlib is required on the *javac* classpath not because of `size` but
 * because Kotlin stamps `@kotlin.Metadata` on every class it emits. Without it,
 * javac cannot resolve the annotation, warns, and `-Werror` fails the build with
 * a message about `Metadata` that names neither Kotlin nor the fix.
 */
fun size(names: List<String>): Int = names.size

fun main() {
    println("size of three: " + size(listOf("a", "b", "c")))
    println("class Java calls: " + Class.forName("SizesKt").simpleName)
    println("static method: " + Class.forName("SizesKt")
        .getDeclaredMethod("size", List::class.java).name)
}
