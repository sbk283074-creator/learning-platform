// Inheritance: extends, super, overriding, and what instanceof means.
const sep = (t) => console.log("\n-- " + t);

class Shape {
  constructor(name) {
    this.name = name;
  }
  area() {
    return 0;
  }
  describe() {
    return `${this.name} area ${this.area()}`;
  }
  static kind() {
    return "shape";
  }
}

class Rect extends Shape {
  constructor(w, h) {
    super("rect");           // must run before `this` is usable
    this.w = w;
    this.h = h;
  }
  area() {
    return this.w * this.h;
  }
  describe() {
    return `[${super.describe()}]`;   // super reaches the parent method
  }
}

const r = new Rect(3, 4);

sep("the chain now has one more link");
console.log("r.area()                        ", r.area());
console.log("r.describe()                    ", r.describe());
console.log("r instanceof Rect               ", r instanceof Rect);
console.log("r instanceof Shape              ", r instanceof Shape);
console.log("r instanceof Object             ", r instanceof Object);
console.log("getPrototypeOf(Rect.prototype) === Shape.prototype", Object.getPrototypeOf(Rect.prototype) === Shape.prototype);

sep("statics are inherited too, through the constructor's own prototype");
console.log("Rect.kind()                     ", Rect.kind());
console.log("Object.hasOwn(Rect, 'kind')     ", Object.hasOwn(Rect, "kind"));

sep("own fields are per instance; methods are still shared");
console.log("Object.keys(r)                  ", JSON.stringify(Object.keys(r)));
console.log("hasOwn(r, 'area')               ", Object.hasOwn(r, "area"));

sep("instanceof walks the chain, so a plain object fails it");
const fake = { name: "rect", w: 3, h: 4, area() { return 12; } };
console.log("fake instanceof Rect            ", fake instanceof Rect);
console.log("duck typing would have said yes ", typeof fake.area === "function");

sep("typeof does not know about subclasses at all");
console.log("typeof r                        ", typeof r);
console.log("r.constructor.name              ", r.constructor.name);
