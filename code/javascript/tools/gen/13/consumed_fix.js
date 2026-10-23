// The fix: never store an iterator.  Store the data, and produce a new
// iterator for each consumer.
const sep = (t) => console.log("\n-- " + t);

class Feed {
  #items;

  constructor(items) {
    this.#items = items;
  }

  *#make() {
    for (const n of this.#items) {
      yield n;
    }
  }

  // A new generator per call, so every call starts from the beginning.
  total() {
    let sum = 0;
    for (const n of this.#make()) sum += n;
    return sum;
  }

  count() {
    let n = 0;
    for (const v of this.#make()) n += 1;
    return n;
  }

  // Making the object itself iterable is what lets it compose with the
  // rest of the language.
  [Symbol.iterator]() {
    return this.#make();
  }
}

const feed = new Feed([1, 2, 3]);

sep("every reader gets the whole stream");
console.log("total()           ", feed.total());
console.log("count()           ", feed.count());
console.log("total() again     ", feed.total());

sep("and because it is iterable, it works with everything else");
console.log("[...feed]         ", JSON.stringify([...feed]));
console.log("[...feed] again   ", JSON.stringify([...feed]));
console.log("map               ", JSON.stringify([...feed].map((n) => n * 2)));
console.log("spread into Math  ", Math.max(...feed));

sep("the same fix in its smallest form: hand out a generator, not the cursor");
function* rows() {
  yield "a";
  yield "b";
}
const makeRows = () => rows();
console.log("first spread      ", JSON.stringify([...makeRows()]));
console.log("second spread     ", JSON.stringify([...makeRows()]));

sep("and if the underlying data is itself a stream, say so in the name");
class LiveFeed {
  #pages;
  constructor(pages) {
    this.#pages = pages;
  }
  *#make() {
    for (const p of this.#pages) yield p;
  }
  [Symbol.iterator]() {
    return this.#make();
  }
  take(n) {
    const out = [];
    for (const v of this.#make()) {
      if (out.length >= n) break;
      out.push(v);
    }
    return out;
  }
}
const live = new LiveFeed(["p1", "p2", "p3"]);
console.log("take(2)           ", JSON.stringify(live.take(2)));
console.log("take(2) again     ", JSON.stringify(live.take(2)));
console.log("each call restarts, which is what a caller expects from take()");
