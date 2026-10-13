// A chain of microtasks keeps the queue non-empty, so the timer has to
// wait for the chain to finish.  The chain is bounded here on purpose:
// an unbounded one would hang the process, which is the real lesson.
console.log("sync start");

let ticks = 0;

function spin() {
  ticks += 1;
  if (ticks < 5) {
    queueMicrotask(spin);
  }
}

setTimeout(() => console.log(`timer ran, after ${ticks} microtask ticks`), 0);

queueMicrotask(spin);

console.log("sync end, ticks so far:", ticks);
