// An exception thrown from a timer callback has no caller to propagate
// to.  The surrounding try block is long gone by then, so the process
// dies instead.  This is why an async API must hand the error to the
// callback rather than throw it.
setTimeout(() => {
  throw new Error("from a timer, with nothing above it to catch it");
}, 0);

console.log("this line runs before the timer fires");
