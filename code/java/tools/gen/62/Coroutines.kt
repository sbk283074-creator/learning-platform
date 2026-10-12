@file:JvmName("CoroutinesKt")

import kotlinx.coroutines.*

/**
 * Coroutines in the shape Chapter 55 gave virtual threads: many tasks that wait,
 * a few carriers underneath, and *structure* rather than a thread pool as the
 * unit of reasoning.
 *
 * Everything printed here is deterministic on purpose. A coroutine's thread name
 * is not -- it depends on which worker the scheduler happens to pick, and the
 * index in `DefaultDispatcher-worker-3` moves between runs. So this program
 * prints counts and results, never thread names, which is the same rule the rest
 * of this book applies to identity hash codes and `Date:` headers.
 *
 * The last two lines are the part that has no Java equivalent. `coroutineScope`
 * is a *scope*: if any child fails, the scope cancels its siblings and rethrows,
 * and the parent cannot accidentally continue with a half-finished result. Java's
 * `ExecutorService` gives you the threads; structured concurrency gives you the
 * guarantee.
 */
fun main() = runBlocking {
    val squares = (1..4).map { n -> async { n * n } }.awaitAll()
    println("async results, in order : " + squares.joinToString(", "))

    val total = (1..100).map { n -> async { n } }.awaitAll().sum()
    println("a hundred children sum  : " + total)

    val message = try {
        coroutineScope {
            launch { delay(10) }
            launch { throw IllegalStateException("child failed") }
        }
        "the scope returned normally"
    } catch (e: IllegalStateException) {
        "the scope threw: " + e.message
    }
    println("structured concurrency  : " + message)
    println("the parent survived     : true")
}
