// The fix: a constructor builds state and nothing else.  Anything that
// needs the finished object runs after the object exists.
const sep = (t) => console.log("\n-- " + t);

class Report {
  constructor(title) {
    this.title = title;
    this.rows = [];
  }
  render() {
    console.log("render called for", this.title);
  }
}

class SalesReport extends Report {
  total = 0;
  render() {
    console.log("SalesReport.render: title =", this.title, "total =", this.total);
  }
}

sep("now the caller decides when the object is ready");
const s = new SalesReport("Q3");
s.total = 1200;
s.render();

sep("a static factory keeps the convenience without the trap");
class SalesReport2 extends Report {
  total = 0;
  static build(title, total) {
    const r = new SalesReport2(title);
    r.total = total;
    r.render();
    return r;
  }
  render() {
    console.log("built:", this.title, this.total);
  }
}
const built = SalesReport2.build("Q4", 900);
console.log("returned object total =", built.total);

sep("and a private method is safe to call from the constructor");
class Safe {
  #ready = false;
  constructor() {
    this.#ready = true;
    this.#log();          // #log cannot be overridden outside the class
  }
  #log() {
    console.log("private method ran, ready =", this.#ready);
  }
}
new Safe();
