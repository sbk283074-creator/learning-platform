// Exercise 4: one function delivering synchronously and asynchronously,
// and the fix that makes both paths agree.
const cache = new Map();

function badGet(id, cb) {
  if (cache.has(id)) {
    return cb(null, `cached ${id}`);      // synchronous on a hit
  }
  setTimeout(() => {
    cache.set(id, `loaded ${id}`);
    cb(null, `loaded ${id}`);
  }, 0);
}

function goodGet(id, cb) {
  const deliver = (value) => queueMicrotask(() => cb(null, value));
  if (cache.has(id)) {
    return deliver(`cached ${id}`);       // deferred, like every other path
  }
  setTimeout(() => {
    cache.set(id, `loaded ${id}`);
    deliver(`loaded ${id}`);
  }, 0);
}

// `after` is set on the line following the call, so it records whether the
// callback had already run by then.
function probe(fn, id) {
  return new Promise((resolve) => {
    let after = false;
    fn(id, (err, value) => resolve({ value, after }));
    after = true;
  });
}

(async () => {
  console.log("-- the inconsistent version");
  console.log("  miss:", JSON.stringify(await probe(badGet, 1)));
  console.log("  hit :", JSON.stringify(await probe(badGet, 1)));

  console.log("-- the deferred version");
  console.log("  miss:", JSON.stringify(await probe(goodGet, 2)));
  console.log("  hit :", JSON.stringify(await probe(goodGet, 2)));

  console.log("the first pair disagrees with itself; the second pair does not");
})();
