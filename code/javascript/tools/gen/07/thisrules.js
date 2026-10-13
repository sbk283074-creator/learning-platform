"use strict";
// The four ways `this` gets its value, in the order the spec tries them.
const sep = (t) => console.log("\n-- " + t);

const counter = {
  n: 0,
  bump() {
    this.n += 1;
    return this.n;
  },
};

sep("1. called as a method: this is the object before the dot");
console.log("counter.bump()".padEnd(30), counter.bump());
console.log("counter.bump()".padEnd(30), counter.bump());
console.log("counter.n".padEnd(30), counter.n);

sep("2. called bare: this is undefined in strict mode");
const loose = counter.bump;
try {
  loose();
} catch (err) {
  console.log("loose()".padEnd(30), `${err.constructor.name}: ${err.message}`);
}

sep("3. call and apply set this explicitly");
console.log("bump.call({n:10})".padEnd(30), counter.bump.call({ n: 10 }));
console.log("bump.apply({n:20})".padEnd(30), counter.bump.apply({ n: 20 }));

sep("4. bind returns a new function with this fixed for good");
const bound = counter.bump.bind({ n: 100 });
console.log("bound()".padEnd(30), bound());
console.log("bound() again".padEnd(30), bound());
console.log("bound.call({n:0}) is ignored".padEnd(30), bound.call({ n: 0 }));

sep("new is not on that list -- it wins over everything");
function Point(x, y) {
  this.x = x;
  this.y = y;
}
const p = new Point(3, 4);
console.log("p.x, p.y".padEnd(30), p.x, p.y);
console.log("p instanceof Point".padEnd(30), p instanceof Point);
try {
  Point(5, 6);
} catch (err) {
  console.log("Point(5, 6) without new".padEnd(30), `${err.constructor.name}: ${err.message}`);
}
console.log("this in a sloppy-mode bare call".padEnd(30), (function () { return this; })() === undefined);
