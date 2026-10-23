// The fix: one delivery mechanism for every path, so the caller can
// reason about the order without knowing which branch was taken.
const sep = (t) => console.log("\n-- " + t);

const cache = new Map();

// Every result is delivered through this, and only through this.
function defer(fn) {
  queueMicrotask(fn);
}

function getUser(id, cb) {
  const deliver = (err, user) => defer(() => cb(err, user));

  if (cache.has(id)) {
    deliver(null, cache.get(id));       // still deferred
    return;
  }
  setTimeout(() => {
    const user = { id, name: `user${id}` };
    cache.set(id, user);
    deliver(null, user);
  }, 0);
}

function call(id) {
  return new Promise((resolve) => {
    let ready = false;
    getUser(id, (err, user) => resolve({ user, ready }));
    ready = true;
    console.log("  after the call returned, ready =", ready);
  });
}

(async () => {
  sep("a cache miss, deferred");
  const first = await call(7);
  console.log("  the callback saw ready =", first.ready);

  sep("a cache hit, deferred the same way");
  const second = await call(7);
  console.log("  the callback saw ready =", second.ready);

  sep("both callbacks now see the same world");
  console.log("which mechanism you pick matters less than using only one of them");
})();
