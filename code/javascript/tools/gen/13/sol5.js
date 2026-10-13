// Exercise 5: the iterator that was stored instead of created.
const sep = (t) => console.log("\n-- " + t);

class Broken {
  #items;
  #stream;

  constructor(items) {
    this.#items = items;
    this.#stream = this.#make();       // created once, at construction
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  sum() {
    let total = 0;
    for (const n of this.#stream) total += n;
    return total;
  }

  count() {
    let seen = 0;
    for (const _ of this.#stream) seen += 1;
    return seen;
  }
}

class Fixed {
  #items;

  constructor(items) {
    this.#items = items;
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  sum() {
    let total = 0;
    for (const n of this.#make()) total += n;
    return total;
  }

  count() {
    let seen = 0;
    for (const _ of this.#make()) seen += 1;
    return seen;
  }

  [Symbol.iterator]() {
    return this.#make();
  }
}

sep("a stored iterator is consumed by the first reader");
const broken = new Broken([1, 2, 3]);
console.log("sum()        ", broken.sum());
console.log("count()      ", broken.count());
console.log("sum() again  ", broken.sum(), "(0, and nothing threw)");

sep("creating one per call fixes it");
const fixed = new Fixed([1, 2, 3]);
console.log("sum()        ", fixed.sum());
console.log("count()      ", fixed.count());
console.log("sum() again  ", fixed.sum());

sep("and being iterable lets it compose with the rest of the language");
console.log("[...fixed]   ", JSON.stringify([...fixed]));
console.log("Math.max     ", Math.max(...fixed));

sep("the bug is invisible because both readers return plausible numbers");
console.log("a count of 0 and a sum of 0 look like empty input, not like a bug");
