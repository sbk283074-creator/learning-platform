// Accessors: a property that runs code.  They look like fields and are
// not, which changes what Object.keys and spread can see.
const sep = (t) => console.log("\n-- " + t);

class Temperature {
  #celsius = 0;

  constructor(c) {
    this.celsius = c;              // goes through the setter below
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

sep("the setter runs on assignment, including inside the constructor");
console.log("t.celsius     ", t.celsius);
console.log("t.fahrenheit  ", t.fahrenheit);

sep("so it can refuse a value");
try {
  new Temperature("warm");
} catch (err) {
  console.log("new Temperature('warm')", `${err.constructor.name}: ${err.message}`);
}

sep("a getter is a property read, so it is not a key");
console.log("Object.keys(t)             ", JSON.stringify(Object.keys(t)));
console.log("getOwnPropertyNames        ", JSON.stringify(Object.getOwnPropertyNames(t)));
console.log("'celsius' in t             ", "celsius" in t);
console.log("hasOwn(t, 'celsius')       ", Object.hasOwn(t, "celsius"));
const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(t), "celsius");
console.log("descriptor on the proto    ", JSON.stringify(Object.keys(desc)), desc.get ? "has get" : "no get");

sep("spread and JSON do not see it, which is the classic surprise");
console.log("JSON.stringify(t)          ", JSON.stringify(t));
console.log("{ ...t }                   ", JSON.stringify({ ...t }));
console.log("explicitly, it does        ", JSON.stringify({ c: t.celsius }));

sep("a getter with no setter is read-only -- and sloppy mode hides that");
const readOnly = { get half() { return 0.5; } };
readOnly.half = 1;                    // this module is not strict
console.log("after the write, sloppy     ", readOnly.half, "(the write vanished)");

(function () {
  "use strict";
  try {
    readOnly.half = 1;
  } catch (err) {
    console.log("after the write, strict     ", `${err.constructor.name}: ${err.message}`);
  }
})();

sep("and a getter that throws looks like the property itself failed");
const hostile = { get boom() { throw new RangeError("out of range"); } };
try {
  hostile.boom;
} catch (err) {
  console.log("hostile.boom               ", `${err.constructor.name}: ${err.message}`);
}

sep("static accessors work the same way, and can hold class-wide state");
class Registry {
  static #names = [];
  static get count() {
    return Registry.#names.length;
  }
  static add(name) {
    Registry.#names.push(name);
    return Registry.count;
  }
}
Registry.add("a");
console.log("Registry.count after 1 add ", Registry.add("b"));
console.log("descriptor on the class    ", typeof Object.getOwnPropertyDescriptor(Registry, "count").get);
