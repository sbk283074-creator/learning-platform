// Exercise 4: an accessor is code that runs, not a stored value.
const sep = (t) => console.log("\n-- " + t);

class Temperature {
  #celsius = 0;

  constructor(c) {
    this.celsius = c;
  }
  get celsius() {
    return this.#celsius;
  }
  set celsius(next) {
    if (typeof next !== "number" || Number.isNaN(next)) {
      throw new TypeError(`celsius must be a number, got ${String(next)}`);
    }
    this.#celsius = next;
  }
  get fahrenheit() {
    return this.#celsius * 9 / 5 + 32;
  }
  set fahrenheit(f) {
    this.#celsius = (f - 32) * 5 / 9;
  }
}

const t = new Temperature(25);

sep("the setter runs on every assignment, including the one in the constructor");
console.log("t.celsius            ", t.celsius);
console.log("t.fahrenheit         ", t.fahrenheit);
t.fahrenheit = 212;
console.log("after fahrenheit=212 ", t.celsius);

sep("so it can refuse a value");
try {
  t.celsius = "warm";
} catch (err) {
  console.log("t.celsius = 'warm'   ", `${err.constructor.name}: ${err.message}`);
}

sep("a getter is not an own property, so spread and JSON miss it");
console.log("Object.keys(t)       ", JSON.stringify(Object.keys(t)));
console.log("getOwnPropertyNames  ", JSON.stringify(Object.getOwnPropertyNames(t)));
console.log("JSON.stringify(t)    ", JSON.stringify(t));
console.log("{ ...t }             ", JSON.stringify({ ...t }));
console.log("explicitly           ", JSON.stringify({ c: t.celsius, f: t.fahrenheit }));

sep("the descriptor lives on the prototype, and it has a get");
const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(t), "celsius");
console.log("keys of the descriptor", JSON.stringify(Object.keys(d)));
console.log("typeof d.get          ", typeof d.get);
console.log("typeof d.value        ", typeof d.value, "(accessors have no value slot)");

sep("and a getter with no setter is read-only -- silently, in sloppy mode");
const ro = { get half() { return 0.5; } };
ro.half = 1;
console.log("sloppy write          ", ro.half, "(the write vanished)");
(function () {
  "use strict";
  try {
    ro.half = 1;
  } catch (err) {
    console.log("strict write          ", err.constructor.name);
  }
})();
