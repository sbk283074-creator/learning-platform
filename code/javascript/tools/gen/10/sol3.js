// Exercise 3: a private field is not a property at all, so nothing that
// inspects properties can see it.
const sep = (t) => console.log("\n-- " + t);

class Wallet {
  #pence;
  currency = "GBP";

  constructor(pence) {
    this.#pence = pence;
  }
  get pence() {
    return this.#pence;
  }
  deposit(amount) {
    if (!Number.isInteger(amount) || amount <= 0) {
      throw new RangeError(`amount must be a positive integer, got ${amount}`);
    }
    this.#pence += amount;
    return this.#pence;
  }
}

const w = new Wallet(100);

sep("the private field is invisible to every reflection API");
console.log("Object.keys            ", JSON.stringify(Object.keys(w)));
console.log("getOwnPropertyNames    ", JSON.stringify(Object.getOwnPropertyNames(w)));
console.log("JSON.stringify         ", JSON.stringify(w));
console.log("{ ...w }               ", JSON.stringify({ ...w }));
console.log("'#pence' in w          ", "#pence" in w);
console.log("w.pence (the getter)   ", w.pence);

sep("and it cannot be written from outside");
w.pence = 99999;
console.log("after w.pence = 99999  ", w.pence, "(the getter has no setter)");

sep("the setter's validation runs, so a bad value is refused");
try {
  w.deposit(-5);
} catch (err) {
  console.log("deposit(-5)            ", `${err.constructor.name}: ${err.message}`);
}
try {
  w.deposit(1.5);
} catch (err) {
  console.log("deposit(1.5)           ", `${err.constructor.name}: ${err.message}`);
}
console.log("deposit(50)            ", w.deposit(50));

sep("two instances have two independent private fields");
const a = new Wallet(1);
const b = new Wallet(1000);
a.deposit(1);
console.log("a.pence, b.pence       ", a.pence, b.pence);

sep("a static private field is shared by the class, not the instances");
class Counter {
  static #made = 0;
  constructor() {
    Counter.#made += 1;
  }
  static get made() {
    return Counter.#made;
  }
}
new Counter();
new Counter();
console.log("Counter.made           ", Counter.made);
console.log("on an instance?        ", Object.getOwnPropertyNames(new Counter()));
