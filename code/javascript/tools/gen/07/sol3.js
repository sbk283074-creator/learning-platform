// Exercise 3: the same object written two ways, one of which survives
// having its method detached.
const broken = {
  count: 0,
  inc() {
    this.count += 1;
    return this.count;
  },
};

const fixed = (() => {
  let count = 0;
  return {
    inc() {
      count += 1;
      return count;
    },
    get value() {
      return count;
    },
  };
})();

const detachedBroken = broken.inc;
const detachedFixed = fixed.inc;

console.log("broken.inc()".padEnd(22), broken.inc());
try {
  detachedBroken();
} catch (err) {
  console.log("detachedBroken()".padEnd(22), err.constructor.name);
}
console.log("fixed.inc()".padEnd(22), fixed.inc());
console.log("detachedFixed()".padEnd(22), detachedFixed());
console.log("fixed.value".padEnd(22), fixed.value);
