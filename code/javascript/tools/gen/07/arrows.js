// An arrow function is not a shorter function.  It is a function with no
// this, no arguments and no constructor.
const sep = (t) => console.log("\n-- " + t);

const obj = {
  name: "obj",
  regular() {
    return this.name;
  },
  arrow: () => this?.name ?? "no this of its own",
};

sep("an arrow has no this of its own");
console.log("obj.regular()".padEnd(24), obj.regular());
console.log("obj.arrow()".padEnd(24), obj.arrow());

sep("so it closes over the this of where it was written");
const holder = {
  name: "holder",
  make() {
    return { name: "inner", viaArrow: () => this.name };
  },
};
const m = holder.make();
console.log("m.name".padEnd(24), m.name);
console.log("m.viaArrow()".padEnd(24), m.viaArrow());

sep("no arguments of its own either -- it inherits");
function outer() {
  const inner = () => typeof arguments;
  return inner();
}
console.log("outer(1, 2, 3)".padEnd(24), outer(1, 2, 3));

sep("and it cannot be constructed");
const arrow = () => 1;
try {
  new arrow();
} catch (err) {
  console.log("new arrow()".padEnd(24), `${err.constructor.name}: ${err.message}`);
}

sep("no prototype property at all");
function regular() {}
console.log("regular.prototype".padEnd(24), typeof regular.prototype);
console.log("arrow.prototype".padEnd(24), typeof arrow.prototype);
