// Exercise 1: the order one turn of the event loop runs things in.
// Every line here is a fixed ordering, not a measurement.
const log = (t) => console.log(t);

log("A sync 1");
setTimeout(() => log("F timer 1"), 0);
queueMicrotask(() => log("C queueMicrotask"));
Promise.resolve().then(() => log("D promise then"));
process.nextTick(() => log("B nextTick"));
log("A sync 2");

// Timers keep their registration order, and a microtask queued inside a
// timer runs before the next timer.
setTimeout(() => {
  log("G timer 2");
  Promise.resolve().then(() => log("H microtask inside a timer"));
}, 0);
