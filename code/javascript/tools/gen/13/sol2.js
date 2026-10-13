// Exercise 2: what a generator function actually does.
const sep = (t) => console.log("\n-- " + t);

sep("the body does not start until the first next()");
function* lazy() {
  console.log("  started");
  yield 1;
  console.log("  resumed");
  yield 2;
  console.log("  finished");
}
const it = lazy();
console.log("created");
console.log("next()", JSON.stringify(it.next()));
console.log("next()", JSON.stringify(it.next()));
console.log("next()", JSON.stringify(it.next()));

sep("a return value ends the generator and is not yielded");
function* withReturn() {
  yield 1;
  return 99;
}
console.log("for..of         ", JSON.stringify([...withReturn()]));
const manual = withReturn();
manual.next();
console.log("manual next()   ", JSON.stringify(manual.next()));
console.log("and it stays done", JSON.stringify(manual.next()));

sep("an infinite generator is fine as long as the consumer stops");
function* naturals() {
  let n = 0;
  while (true) {
    yield n++;
  }
}
const taken = [];
for (const n of naturals()) {
  if (n >= 5) break;
  taken.push(n);
}
console.log("first five      ", JSON.stringify(taken));

sep("yield is an expression, so values travel in both directions");
function* accumulator() {
  let total = 0;
  while (true) {
    const add = yield total;
    if (add === undefined) {
      return total;
    }
    total += add;
  }
}
const acc = accumulator();
console.log("next()          ", JSON.stringify(acc.next()));
console.log("next(5)         ", JSON.stringify(acc.next(5)));
console.log("next(7)         ", JSON.stringify(acc.next(7)));
console.log("next()          ", JSON.stringify(acc.next()));

sep("and the first argument to next() is thrown away");
const acc2 = accumulator();
console.log("next(1000)      ", JSON.stringify(acc2.next(1000)), "(the 1000 is discarded)");
