// The bug this chapter is about: a base constructor calling a method the
// subclass overrides, before the subclass's own fields exist.
const sep = (t) => console.log("\n-- " + t);

class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
    this.render();                 // looks helpful; it is the bug
  }
  render() {
    console.log("render called for", this.title);
  }
}

class SalesReport extends Report {
  total = 0;                       // initialised AFTER super() returns
  render() {
    console.log("SalesReport.render: title =", this.title, "total =", this.total);
  }
}

sep("the base class alone is fine");
new Report("plain");

sep("the subclass is not");
const s = new SalesReport("Q3");
console.log("after construction, total =", s.total);

sep("field initialisation order is the reason");
class Order {
  step = "base field";
  constructor() {
    console.log("  in base constructor, this.step =", this.step);
  }
}
class Later extends Order {
  step = "derived field";
}
new Later();
console.log("this is the order: super() runs, then the derived fields, then the body");
