// for..of does not know about arrays.  It knows about one method name.
const sep = (t) => console.log("\n-- " + t);

const range = {
  from: 1,
  to: 4,
  [Symbol.iterator]() {
    let current = this.from;
    const last = this.to;
    return {
      next() {
        return current <= last
          ? { value: current++, done: false }
          : { value: undefined, done: true };
      },
      // An iterator must itself be iterable, or `for..of` cannot use it.
      [Symbol.iterator]() {
        return this;
      },
    };
  },
};

sep("an object with Symbol.iterator works everywhere an array does");
console.log("[...range]        ", JSON.stringify([...range]));
const collected = [];
for (const n of range) collected.push(n * 10);
console.log("for..of           ", JSON.stringify(collected));
console.log("Array.from        ", JSON.stringify(Array.from(range)));
const [first, second] = range;
console.log("destructuring     ", JSON.stringify([first, second]));

sep("the iterator is stateful, so it is used up");
const it = range[Symbol.iterator]();
console.log("first next()      ", JSON.stringify(it.next()));
console.log("second next()     ", JSON.stringify(it.next()));

sep("spreading twice starts over, because each spread asks for a new iterator");
console.log("again             ", JSON.stringify([...range]));
console.log("and again         ", JSON.stringify([...range]));

sep("array-like is not iterable -- the two are different questions");
const arrayLike = { 0: "a", 1: "b", length: 2 };
console.log("Array.from works  ", JSON.stringify(Array.from(arrayLike)));
try {
  [...arrayLike];
} catch (err) {
  console.log("spread does not   ", `${err.constructor.name}: ${err.message}`);
}
console.log("typeof arrayLike[Symbol.iterator]", typeof arrayLike[Symbol.iterator]);

sep("what already has Symbol.iterator");
for (const name of ["Array", "String", "Set", "Map"]) {
  const ctor = globalThis[name];
  console.log(`  ${name.padEnd(7)}`, typeof ctor.prototype[Symbol.iterator]);
}
console.log("  Object ", typeof Object.prototype[Symbol.iterator], "(and that is why `for..of` on a plain object throws)");
try {
  for (const x of { a: 1 }) void x;
} catch (err) {
  console.log("for..of on {}     ", `${err.constructor.name}: ${err.message}`);
}

sep("a string iterates by code point, not by code unit");
const emoji = "a\u{1F600}b";
console.log("length            ", emoji.length);
console.log("[...emoji].length ", [...emoji].length);
console.log("[...emoji]        ", JSON.stringify([...emoji]));
