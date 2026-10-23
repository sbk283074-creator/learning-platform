// The fix: commit the flag only after the call has succeeded, so a
// failure leaves the closure in a state that can be retried.
const sep = (t) => console.log("\n-- " + t);

function once(fn) {
  let called = false;
  let result;
  return (...args) => {
    if (!called) {
      const value = fn(...args);   // if this throws, nothing was committed
      called = true;
      result = value;
    }
    return result;
  };
}

let attempts = 0;
const connect = once(() => {
  attempts += 1;
  if (attempts < 3) {
    throw new Error(`connection refused (attempt ${attempts})`);
  }
  return `connected on attempt ${attempts}`;
});

sep("failures are retried, and the success is cached");
for (let i = 1; i <= 3; i++) {
  try {
    console.log(`call ${i}     `, connect());
  } catch (err) {
    console.log(`call ${i}     `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made", attempts);

sep("after the success, later calls do not call the underlying function again");
console.log("call 4     ", connect());
console.log("call 5     ", connect());
console.log("attempts made", attempts);

sep("the same fix works when the wrapped function returns undefined legitimately");
let ran = 0;
const sideEffect = once(() => {
  ran += 1;
  return undefined;                 // a legitimate undefined
});
console.log("first      ", String(sideEffect()), "ran:", ran);
console.log("second     ", String(sideEffect()), "ran:", ran);
console.log("so the flag, not the result, is what marks it done");
