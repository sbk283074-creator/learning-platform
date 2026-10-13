// A one-time initialiser built from a closure.  It marks itself as done
// before it knows whether it worked.
const sep = (t) => console.log("\n-- " + t);

function once(fn) {
  let called = false;
  let result;
  return (...args) => {
    if (!called) {
      called = true;            // set before the call -- this is the bug
      result = fn(...args);
    }
    return result;
  };
}

let attempts = 0;
const connect = once(() => {
  attempts += 1;
  if (attempts === 1) {
    throw new Error("connection refused");
  }
  return `connected on attempt ${attempts}`;
});

sep("the first attempt fails, which is the situation the retry exists for");
try {
  connect();
} catch (err) {
  console.log("attempt 1  ", `${err.constructor.name}: ${err.message}`);
}

sep("the second attempt silently returns undefined instead of retrying");
console.log("attempt 2  ", String(connect()));
console.log("attempt 3  ", String(connect()));
console.log("attempts actually made", attempts);

sep("the flag is the only reason, and it is already true");
const probe = once(() => "ran");
console.log("a healthy call works once", probe(), probe());

sep("and the failure is invisible: nothing throws, the value is just missing");
const value = connect();
console.log("typeof value", typeof value);
console.log("if (value === undefined) looks like 'not ready yet', forever");
