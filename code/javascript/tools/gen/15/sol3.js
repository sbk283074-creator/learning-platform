// Exercise 3: the error-first convention, and what it does not do.
const db = { ada: 1, grace: 2 };

function lookup(name, cb) {
  if (typeof name !== "string") {
    return cb(new TypeError("name must be a string"));
  }
  if (!(name in db)) {
    return cb(new Error(`no such name: ${name}`));
  }
  return cb(null, db[name]);
}

const results = [];
lookup("ada", (err, id) => results.push(err ? `err ${err.message}` : `id ${id}`));
lookup("nobody", (err, id) => results.push(err ? `err ${err.message}` : `id ${id}`));
lookup(42, (err, id) => results.push(err ? `${err.constructor.name}: ${err.message}` : `id ${id}`));
console.log("results", JSON.stringify(results));

// The error slot is a convention.  Nothing stops a caller ignoring it.
lookup("nobody", (err) => {
  console.log("reading on anyway:", err.message);
});

// A throw from a synchronous callback reaches the caller, because the
// callback is just a call on the same stack.
try {
  lookup("ada", () => {
    throw new Error("boom in the callback");
  });
} catch (err) {
  console.log("caught by the caller:", err.message);
}

console.log("a synchronous API can be wrapped in try/catch; an asynchronous one cannot");
