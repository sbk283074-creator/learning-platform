// The class syntax: what goes on the prototype and what goes on the
// instance.  The distinction is where most class bugs start.
const sep = (t) => console.log("\n-- " + t);

class Counter {
  // A class body is always strict mode, with no directive needed.
  count = 0;                       // instance field, one per object
  static created = 0;              // static field, one for the class
  #step = 1;                       // private field, not enumerable

  constructor(label, step = 1) {
    this.label = label;
    this.#step = step;
    Counter.created += 1;
  }

  increment() {
    this.count += this.#step;
    return this.count;
  }

  static make(label) {
    return new Counter(label);
  }
}

const a = new Counter("a", 2);
const b = new Counter("b");

sep("methods live on the prototype, fields on the instance");
console.log("Object.keys(a)              ", JSON.stringify(Object.keys(a)));
console.log("hasOwn(a, 'increment')      ", Object.hasOwn(a, "increment"));
console.log("hasOwn(Counter.prototype, 'increment')", Object.hasOwn(Counter.prototype, "increment"));
console.log("a.increment === b.increment ", a.increment === b.increment);

sep("a private field is not a key at all");
console.log("'#step' in a                ", "#step" in a);
console.log("a.increment()               ", a.increment());
console.log("a.increment()               ", a.increment());

sep("each instance got its own copy of the field");
console.log("a.count / b.count           ", `${a.count} / ${b.count}`);
console.log("Counter.created             ", Counter.created);

sep("a static method is just a property of the constructor");
console.log("typeof Counter.make         ", typeof Counter.make);
console.log("Counter.make('c').label     ", Counter.make("c").label);
console.log("Counter.created             ", Counter.created);

sep("and the class itself is a function with the fields hung off it");
console.log("typeof Counter              ", typeof Counter);
console.log("own props of Counter        ", JSON.stringify(Object.getOwnPropertyNames(Counter)));
