// A feed that builds its iterator once and stores it.  The first reader
// gets the data; every later reader gets an empty stream.
const sep = (t) => console.log("\n-- " + t);

class Feed {
  #items;
  #stream;

  constructor(items) {
    this.#items = items;
    this.#stream = this.#make();       // created once, here
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  total() {
    let sum = 0;
    for (const n of this.#stream) sum += n;
    return sum;
  }

  count() {
    let n = 0;
    for (const v of this.#stream) n += 1;
    return n;
  }

  first() {
    for (const v of this.#stream) return v;
    return undefined;
  }
}

const feed = new Feed([1, 2, 3]);

sep("the first reader gets everything, because the iterator is fresh");
console.log("total()           ", feed.total());

sep("the second reader gets nothing, and reports it without error");
console.log("count()           ", feed.count());
console.log("first()           ", String(feed.first()));
console.log("total() again     ", feed.total());

sep("nothing throws, so the failure is a wrong number in a report");
console.log("a count of 0 and a total of 0 are both perfectly plausible values");

sep("the same trap in its smallest form");
function* rows() {
  yield "a";
  yield "b";
}
const shared = rows();
console.log("first spread      ", JSON.stringify([...shared]));
console.log("second spread     ", JSON.stringify([...shared]));
console.log("an iterator is a cursor, not a collection");
