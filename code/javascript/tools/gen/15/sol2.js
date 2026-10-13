// Exercise 2: a microtask chain keeps the loop busy, so a timer has to
// wait for it.  The chain is bounded here on purpose -- an unbounded one
// would never let the process continue.
let ticks = 0;
const LIMIT = 4;

setTimeout(() => console.log(`timer finally ran after ${ticks} ticks`), 0);

function spin() {
  ticks += 1;
  if (ticks < LIMIT) {
    queueMicrotask(spin);
  } else {
    console.log(`chain finished at ${ticks} ticks`);
  }
}

queueMicrotask(spin);

console.log("sync done, ticks =", ticks);
