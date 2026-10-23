// Exercise 5: a class that calls an overridable method from its
// constructor, and the two ways to make it safe.
const sep = (t) => console.log("\n-- " + t);

sep("the bug: the base constructor runs before the subclass's fields exist");
class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
    this.render();
  }
  render() {
    console.log("  Report.render:", this.title);
  }
}

class SalesReport extends Report {
  total = 0;
  render() {
    console.log("  SalesReport.render: title =", this.title, "total =", this.total);
  }
}

new Report("plain");
new SalesReport("Q3");
console.log("after construction, total =", new SalesReport("Q4").total);

sep("fix 1: the constructor builds state and nothing else");
class Report2 {
  constructor(title) {
    this.title = title;
    this.rows = [];
  }
  render() {
    console.log("  Report2.render:", this.title);
  }
}
class SalesReport2 extends Report2 {
  total = 0;
  render() {
    console.log("  SalesReport2.render:", this.title, this.total);
  }
}
const r = new SalesReport2("Q3");
r.total = 1200;
r.render();

sep("fix 2: a static factory, which keeps the one-call convenience");
class SalesReport3 extends Report2 {
  total = 0;
  static build(title, total) {
    const out = new SalesReport3(title);
    out.total = total;
    out.render();
    return out;
  }
  render() {
    console.log("  built:", this.title, this.total);
  }
}
const built = SalesReport3.build("Q4", 900);
console.log("returned total =", built.total);

sep("and a private method is safe to call from the constructor");
class Safe {
  #ready = false;
  constructor() {
    this.#ready = true;
    this.#log();
  }
  #log() {
    console.log("  private method ran, ready =", this.#ready);
  }
}
new Safe();
console.log("a #method cannot be overridden from outside the class body, so the");
console.log("virtual-call problem does not arise for it");
