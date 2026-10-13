"use strict";
// The same bug in the shape you will actually meet it: a method handed to
// forEach, a timer, or an event listener.
const sep = (t) => console.log("\n-- " + t);

class Tally {
  constructor() {
    this.total = 0;
  }
  add(n) {
    this.total += n;
    return this.total;
  }
}

const t = new Tally();

sep("called on the instance, it works");
console.log("t.add(5)".padEnd(26), t.add(5));
console.log("t.total".padEnd(26), t.total);

sep("handed to forEach, this is undefined");
try {
  [1, 2, 3].forEach(t.add);
} catch (err) {
  console.log("forEach(t.add)".padEnd(26), `${err.constructor.name}: ${err.message}`);
}

sep("fix 1: an arrow wrapper keeps the receiver");
[1, 2, 3].forEach((n) => t.add(n));
console.log("after the wrapper".padEnd(26), t.total);

sep("fix 2: bind once, reuse everywhere");
const bound = t.add.bind(t);
[1, 2, 3].forEach(bound);
console.log("after bind".padEnd(26), t.total);

sep("fix 3: a class field that is already an arrow");
class Tally2 {
  constructor() {
    this.total = 0;
  }
  add = (n) => {
    this.total += n;
    return this.total;
  };
}
const t2 = new Tally2();
[1, 2, 3].forEach(t2.add);
console.log("after a field arrow".padEnd(26), t2.total);

sep("note that forEach passes three arguments, and add ignores two");
[10, 20].forEach((n, i) => console.log(`  n=${n} i=${i}`));
