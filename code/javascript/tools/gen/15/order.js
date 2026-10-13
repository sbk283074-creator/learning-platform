// One turn of the event loop, in order.  Nothing here is a measurement:
// every line is a fixed ordering, so the transcript is reproducible.
console.log("1 sync start");

setTimeout(() => console.log("6 timer (macrotask)"), 0);

queueMicrotask(() => console.log("4 microtask via queueMicrotask"));

Promise.resolve().then(() => console.log("5 microtask via promise"));

process.nextTick(() => console.log("3 nextTick"));

console.log("2 sync end");

// The output is a fixed 1-to-6 ordering: every line of synchronous code
// first, then the nextTick queue, then the microtask queue, then timers.
// Nothing above or below this comment is a measurement.
