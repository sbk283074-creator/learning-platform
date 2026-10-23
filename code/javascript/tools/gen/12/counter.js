// A closure is a function plus the bindings it was written among.  The
// bindings outlive the call that created them.
const sep = (t) => console.log("\n-- " + t);

function makeCounter(start = 0) {
  let count = start;                 // nobody outside can reach this
  return {
    inc: () => ++count,
    dec: () => --count,
    get: () => count,
  };
}

sep("each call to the factory makes a new binding");
const a = makeCounter();
const b = makeCounter(10);
a.inc();
a.inc();
b.inc();
console.log("a.get() b.get()  ", a.get(), b.get());
console.log("a and b share?   ", a.get === b.get);

sep("the closures from one call share one binding");
const c = makeCounter(100);
const first = c.inc;
const second = c.inc;
first();
second();
console.log("two detached incs", c.get());

sep("the binding is not a property of the object, so it cannot be reached");
console.log("Object.keys(a)   ", JSON.stringify(Object.keys(a)));
console.log("'count' in a     ", "count" in a);
console.log("a.count          ", a.count);

sep("and the binding survives after the factory has returned");
function makeAccumulator() {
  const seen = [];
  return (v) => {
    seen.push(v);
    return seen.length;
  };
}
const acc = makeAccumulator();
console.log("acc('x') acc('y')", acc("x"), acc("y"));
console.log("a second accumulator starts over", makeAccumulator()("z"));

sep("a loop in a factory makes one binding per call, which is the point");
const counters = [makeCounter(1), makeCounter(2), makeCounter(3)];
console.log("all three inc   ", JSON.stringify(counters.map((k) => k.inc())));
console.log("then read them  ", JSON.stringify(counters.map((k) => k.get())));

sep("the module pattern: one binding, several closures over it");
function makeStore(initial) {
  let state = { ...initial };
  const listeners = [];
  return {
    get: (key) => state[key],
    set: (key, value) => {
      state = { ...state, [key]: value };
      listeners.forEach((fn) => fn(key, value));
    },
    on: (fn) => listeners.push(fn),
    snapshot: () => ({ ...state }),
  };
}
const store = makeStore({ theme: "light" });
store.on((k, v) => console.log(`  listener saw ${k} = ${v}`));
store.set("theme", "dark");
console.log("snapshot         ", JSON.stringify(store.snapshot()));
console.log("state is private ", typeof store.state);
