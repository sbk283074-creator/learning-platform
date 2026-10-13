// yield* hands the whole iteration to another iterable and forwards its
// values, and its return value becomes the value of the yield* expression.
const sep = (t) => console.log("\n-- " + t);

function* inner() {
  yield 1;
  yield 2;
  return "inner return";
}

function* outer() {
  const got = yield* inner();
  console.log("  yield* produced", JSON.stringify(got));
  yield "after";
}

sep("yield* forwards values, and picks up the inner return value");
console.log("outer()           ", JSON.stringify([...outer()]));

sep("without yield*, the inner iterator is a single value, not its contents");
function* naive() {
  yield inner();
  yield "after";
}
console.log("naive()           ", JSON.stringify([...naive()].map((v) => (typeof v === "string" ? v : "<generator>"))));

sep("yield* works on any iterable, not only a generator");
function* mixed() {
  yield* [1, 2];
  yield* "ab";
  yield* new Set([3, 3, 4]);
}
console.log("mixed()           ", JSON.stringify([...mixed()]));

sep("so recursion is a yield* in a loop");
function* tree(node) {
  yield node.name;
  for (const child of node.children) {
    yield* tree(child);
  }
}
const root = {
  name: "root",
  children: [
    { name: "a", children: [{ name: "a1", children: [] }] },
    { name: "b", children: [] },
  ],
};
console.log("depth first       ", JSON.stringify([...tree(root)]));

sep("and delegation keeps the two-way channel open");
function* echo() {
  const first = yield "ready";
  yield `echo: ${first}`;
}
function* front() {
  yield* echo();
  yield "front is done";
}
const it = front();
console.log("next()            ", JSON.stringify(it.next()));
console.log("next('hi')        ", JSON.stringify(it.next("hi")));
console.log("next()            ", JSON.stringify(it.next()));
