/**
 * A member function shadowing an extension function of the same signature.
 *
 * The claim this block exists to check was originally written the other way
 * round: the chapter said kotlinc emits no warning. It does, and this block is
 * why the chapter now says so. A warning is not an error, so the build succeeds
 * and the extension quietly stops being reachable through normal call syntax --
 * which is the real hazard, and a stronger lesson than "there is nothing wrong".
 */
class Greeter {
    fun greet(name: String): String = "member: $name"
}

fun Greeter.greet(name: String): String = "extension: $name"

fun main() {
    println(Greeter().greet("Scout"))
}
