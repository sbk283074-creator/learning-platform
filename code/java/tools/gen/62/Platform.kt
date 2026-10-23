/**
 * The platform-type hole, entered and then closed.
 *
 * `MaybeName.maybeName` is a Java method with no nullability annotation, so its
 * return type arrives in Kotlin as a platform type. The first call walks straight
 * into that: `.length` is allowed, nothing is checked, and it throws. The second
 * converts the value to a real Kotlin type on the line it crosses, and from there
 * the compiler checks every use.
 *
 * The exception is caught and named rather than allowed to crash, because a stack
 * trace is not reproducible text -- but the class is the point.
 */
fun main() {
    val hole = try {
        MaybeName.maybeName("nothing").length
        "no exception"
    } catch (e: NullPointerException) {
        e.javaClass.simpleName
    }
    println("unchecked platform type : " + hole)

    val name: String? = MaybeName.maybeName("nothing")
    println("after converting at the edge : " + (name?.length ?: -1))
    println("and a real value             : " + (MaybeName.maybeName("scout")?.length ?: -1))
}
