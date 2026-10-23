/**
 * A data class with no constructor parameters -- rejected.
 *
 * The rule exists because everything a data class generates is derived from the
 * parameters: `equals`, `hashCode`, `toString`, `copy`, and `componentN`. With
 * none, there is nothing to derive from and the generated members would be
 * either trivial or wrong. Kotlin refuses rather than emitting a class whose
 * `equals` compares nothing.
 */
data class Empty()
