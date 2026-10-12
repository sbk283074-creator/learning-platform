/**
 * The mistake Chapter 13 taught you to fear, written on purpose: calling a member
 * on something that might be null.
 *
 * In Java this compiles and blows up in production. In Kotlin it does not
 * compile, and the message names both the receiver type and the two ways out.
 * That is the whole trade in one diagnostic -- a class of runtime failure moved
 * to the compiler, paid for with a `?.` or a `!!` at every call site.
 */
fun describe(title: String?): Int {
    return title.length
}
