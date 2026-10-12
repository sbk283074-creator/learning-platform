@file:JvmName("SmartenKt")

/**
 * Null safety, as four behaviours rather than a rule.
 *
 * The type is the feature: `String` and `String?` are different types, and the
 * compiler refuses to treat the second as the first. What Java spends Chapter 13
 * preventing by convention -- `Optional`, annotations, code review -- Kotlin
 * spends a type annotation on, and the four lines below are the whole vocabulary:
 *
 *   ?.        call only if not null
 *   ?:        supply a value when the left side is null
 *   !!        assert not-null, and pay for being wrong at runtime
 *   if (x != null)  a smart cast: inside the branch, the type is non-null
 *
 * The `!!` case is caught rather than allowed to crash, because the point is the
 * *exception class*, not a stack trace -- and a stack trace is not reproducible
 * text.
 */
data class Badge(val title: String?, val points: Int)

fun labelOf(badge: Badge): String =
    badge.title?.trim()?.ifEmpty { null } ?: "untitled"

fun main() {
    println("null title    : " + labelOf(Badge(null, 3)))
    println("blank title   : " + labelOf(Badge("   ", 3)))
    println("padded title  : " + labelOf(Badge("  Scout  ", 3)))

    val forced: String? = null
    val outcome = try {
        forced!!.length
        "no exception"
    } catch (e: NullPointerException) {
        e.javaClass.simpleName
    }
    println("forcing with !!: " + outcome)

    val name: String? = "Ranger"
    if (name != null) {
        println("smart cast     : " + name.length + " characters")
    }
}
