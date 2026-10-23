// Exercise 2: a subclass, an override, and what the chain says about it.
const sep = (t) => console.log("\n-- " + t);

class Shape {
  constructor(name) {
    this.name = name;
  }
  area() {
    return 0;
  }
  toString() {
    return `${this.name}(${this.area()})`;
  }
}

class Circle extends Shape {
  constructor(r) {
    super("circle");
    this.r = r;
  }
  area() {
    return Number((Math.PI * this.r ** 2).toFixed(3));
  }
  toString() {
    return `[${super.toString()}]`;
  }
}

const c = new Circle(2);

sep("the override is found before the parent's version");
console.log("c.area()          ", c.area());
console.log("Shape.prototype.area()", Shape.prototype.area());
console.log("c.toString()      ", c.toString());

sep("instanceof walks the chain, so both names are true");
console.log("c instanceof Circle", c instanceof Circle);
console.log("c instanceof Shape ", c instanceof Shape);
console.log("c instanceof Object", c instanceof Object);

sep("the chain itself, one link at a time");
let proto = Object.getPrototypeOf(c);
const names = [];
while (proto !== null) {
  names.push(proto.constructor ? proto.constructor.name : "null-prototype");
  proto = Object.getPrototypeOf(proto);
}
console.log("chain             ", names.join(" -> "));

sep("and `super` reaches the parent's method, not the grandparent's");
class Square extends Circle {
  constructor(side) {
    super(side / 2);
    this.name = "square";
  }
  toString() {
    return `<${super.toString()}>`;
  }
}
const sq = new Square(4);
console.log("sq.toString()     ", sq.toString());
console.log("sq.area()         ", sq.area(), "(from Circle, not Shape)");
console.log("own keys          ", JSON.stringify(Object.keys(sq)));
