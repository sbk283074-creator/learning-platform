// Before `class` existed there was the constructor function and its
// prototype.  The class syntax is a nicer way to write exactly this.
const sep = (t) => console.log("\n-- " + t);

function Point(x, y) {
  this.x = x;
  this.y = y;
}
Point.prototype.describe = function () {
  return `${this.x},${this.y}`;
};

const p = new Point(1, 2);
sep("the three facts about `new`");
console.log("p.describe()          ", p.describe());
console.log("own keys on p         ", JSON.stringify(Object.keys(p)));
console.log("describe is on p      ", Object.hasOwn(p, "describe"));
console.log("describe is on proto  ", Object.hasOwn(Point.prototype, "describe"));
console.log("p.constructor === Point", p.constructor === Point);

sep("the chain a lookup walks");
console.log("Object.getPrototypeOf(p) === Point.prototype", Object.getPrototypeOf(p) === Point.prototype);
console.log("getPrototypeOf(Point.prototype)             ", Object.getPrototypeOf(Point.prototype) === Object.prototype);
console.log("p.toString() is inherited                   ", typeof p.toString);

sep("so a method added to the prototype later is visible to existing objects");
Point.prototype.area = function () {
  return this.x * this.y;
};
console.log("p.area()              ", p.area());

sep("and two objects made from one prototype do not share the method object");
const q = new Point(3, 4);
console.log("p.describe === q.describe", p.describe === q.describe);

sep("forgetting `new` gives this to the global object in sloppy mode");
function Broken(v) {
  this.v = v;
}
const leaked = Broken(7);
console.log("Broken(7) returns     ", String(leaked));
console.log("globalThis.v          ", globalThis.v);
delete globalThis.v;
