// Exercise 1: the same object twice -- once with a constructor function
// and its prototype, once with class syntax.
const sep = (t) => console.log("\n-- " + t);

function PointFn(x, y) {
  this.x = x;
  this.y = y;
}
PointFn.prototype.describe = function () {
  return `${this.x},${this.y}`;
};

class PointCls {
  constructor(x, y) {
    this.x = x;
    this.y = y;
  }
  describe() {
    return `${this.x},${this.y}`;
  }
}

const a = new PointFn(1, 2);
const b = new PointCls(1, 2);

sep("both produce the same shape");
console.log("a.describe()      ", a.describe());
console.log("b.describe()      ", b.describe());
console.log("own keys a / b    ", JSON.stringify(Object.keys(a)), JSON.stringify(Object.keys(b)));

sep("in both, the method is on the prototype, not the instance");
console.log("hasOwn(a, describe)", Object.hasOwn(a, "describe"));
console.log("hasOwn(b, describe)", Object.hasOwn(b, "describe"));
console.log("a.describe === PointFn.prototype.describe", a.describe === PointFn.prototype.describe);
console.log("b.describe === PointCls.prototype.describe", b.describe === PointCls.prototype.describe);

sep("and the two differ in how they can be called");
try {
  PointFn(3, 4);
  console.log("PointFn(3, 4) called without new: no error in sloppy mode");
} catch (err) {
  console.log("PointFn without new", err.constructor.name);
}
try {
  PointCls(3, 4);
} catch (err) {
  console.log("PointCls without new", `${err.constructor.name}: ${err.message}`);
}

sep("a class is a function, but its body is always strict and its prototype is not writable");
console.log("typeof PointCls   ", typeof PointCls);
const desc = Object.getOwnPropertyDescriptor(PointCls, "prototype");
console.log("prototype writable", desc.writable);
