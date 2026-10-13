// Exercise 5: a one-time initialiser, and where the flag belongs.
const sep = (t) => console.log("\n-- " + t);

function onceBroken(fn) {
  let done = false;
  let result;
  return (...a) => {
    if (!done) {
      done = true;                 // committed before we know it worked
      result = fn(...a);
    }
    return result;
  };
}

function onceFixed(fn) {
  let done = false;
  let result;
  return (...a) => {
    if (!done) {
      const value = fn(...a);      // if this throws, nothing was committed
      done = true;
      result = value;
    }
    return result;
  };
}

sep("the broken version gives up after the first failure");
let tries = 0;
const connectBroken = onceBroken(() => {
  tries += 1;
  if (tries < 3) throw new Error(`refused (attempt ${tries})`);
  return `connected on attempt ${tries}`;
});
for (let i = 1; i <= 3; i++) {
  try {
    console.log(`call ${i}      `, connectBroken());
  } catch (err) {
    console.log(`call ${i}      `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made ", tries, "(the retries never happened)");

sep("the fixed version retries, then caches the success");
let tries2 = 0;
const connectFixed = onceFixed(() => {
  tries2 += 1;
  if (tries2 < 3) throw new Error(`refused (attempt ${tries2})`);
  return `connected on attempt ${tries2}`;
});
for (let i = 1; i <= 4; i++) {
  try {
    console.log(`call ${i}      `, connectFixed());
  } catch (err) {
    console.log(`call ${i}      `, `${err.constructor.name}: ${err.message}`);
  }
}
console.log("attempts made ", tries2);

sep("the flag, not the returned value, is what marks it done");
let ran = 0;
const returnsUndefined = onceFixed(() => {
  ran += 1;
  return undefined;
});
console.log("first         ", String(returnsUndefined()), "ran:", ran);
console.log("second        ", String(returnsUndefined()), "ran:", ran);
console.log("so a legitimate undefined must not be read as 'not yet'");
