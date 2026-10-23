// A function that sometimes calls back synchronously and sometimes does
// not.  This is the bug known as releasing Zalgo, and it is a data race
// you can write by accident.
const sep = (t) => console.log("\n-- " + t);

const cache = new Map();

function getUser(id, cb) {
  if (cache.has(id)) {
    cb(null, cache.get(id));            // cache hit: synchronous
    return;
  }
  setTimeout(() => {                    // cache miss: asynchronous
    const user = { id, name: `user${id}` };
    cache.set(id, user);
    cb(null, user);
  }, 0);
}

// `ready` is set on the line after the call.  Whether the callback sees
// false or true is decided by which branch getUser took.
function call(id) {
  return new Promise((resolve) => {
    let ready = false;
    getUser(id, (err, user) => resolve({ user, ready }));
    ready = true;
    console.log("  after the call returned, ready =", ready);
  });
}

(async () => {
  sep("the first call misses the cache, so the callback runs later");
  const first = await call(1);
  console.log("  the callback saw ready =", first.ready);

  sep("the second call hits the cache, so the callback runs immediately");
  const second = await call(1);
  console.log("  the callback saw ready =", second.ready);

  sep("the same function, the same argument, two different orders");
  console.log("so any code after the call has to be correct both ways, and usually is not");
})();
