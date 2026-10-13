// The microtask queue is drained completely before the loop moves on,
// and microtasks queued by microtasks join the same queue.
console.log("sync start");

setTimeout(() => console.log("timer, which is last"), 0);

queueMicrotask(() => {
  console.log("microtask A");
  queueMicrotask(() => console.log("  A queued another microtask"));
  Promise.resolve().then(() => console.log("  A queued a promise"));
});

queueMicrotask(() => console.log("microtask B"));

console.log("sync end");
