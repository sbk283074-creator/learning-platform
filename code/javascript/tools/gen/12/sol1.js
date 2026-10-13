// Exercise 1: a closure is a function plus the bindings it was written among.
const sep = (t) => console.log("\n-- " + t);

sep("an inner function sees the outer function's bindings");
function outer(x) {
  function inner(y) {
    return x + y;
  }
  return inner;
}
const add10 = outer(10);
console.log("add10(5)      ", add10(5));
console.log("add10(1)      ", add10(1), "(x is still 10 after outer returned)");

sep("two calls to the factory make two independent bindings");
function makeWallet(opening) {
  let amount = opening;
  return {
    deposit: (n) => (amount += n),
    balance: () => amount,
  };
}
const w1 = makeWallet(100);
const w2 = makeWallet(0);
w1.deposit(50);
console.log("w1 balance    ", w1.balance());
console.log("w2 balance    ", w2.balance(), "(untouched by w1)");

sep("the binding is invisible from outside -- it is not a property");
console.log("Object.keys(w1)", JSON.stringify(Object.keys(w1)));
console.log("'amount' in w1", "amount" in w1, "(the private binding is not a key)");
console.log("w1.amount     ", w1.amount, "(unreachable from out here)");

sep("several closures made in one call share one binding");
function makePair() {
  let n = 0;
  return { inc: () => ++n, read: () => n };
}
const pair = makePair();
pair.inc();
pair.inc();
console.log("after 2 incs  ", pair.read());
const detachedInc = pair.inc;
detachedInc();
console.log("after detached", pair.read(), "(the binding is shared, not copied)");

sep("and the binding outlives the call that created it");
function counterFrom(start) {
  let n = start;
  return () => ++n;
}
const tick = counterFrom(0);
console.log("tick() x3     ", tick(), tick(), tick());
console.log("a fresh one   ", counterFrom(100)(), "(a separate binding)");
