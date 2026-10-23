// Exercise 3: handing an iteration to something else with `yield*`.
const sep = (t) => console.log("\n-- " + t);

function* letters() {
  yield "a";
  yield "b";
}
function* digits() {
  yield 1;
  yield 2;
}

sep("yield* forwards every value from the inner iterable");
function* combined() {
  yield* letters();
  yield* digits();
}
console.log("combined()      ", JSON.stringify([...combined()]));

sep("without yield* the inner iterator is one value, not its contents");
function* naive() {
  yield letters();
  yield* digits();
}
console.log("naive()         ",
  JSON.stringify([...naive()].map((v) => (typeof v === "object" ? "<generator>" : v))));

sep("the inner return value becomes the value of the yield* expression");
function* withReturn() {
  yield 1;
  return "inner done";
}
function* outer() {
  const got = yield* withReturn();
  yield `inner said ${got}`;
}
console.log("outer()         ", JSON.stringify([...outer()]));

sep("yield* takes any iterable, including an array and a string");
function* mixed() {
  yield* [1, 2];
  yield* "ab";
  yield* new Set([3, 3]);
}
console.log("mixed()         ", JSON.stringify([...mixed()]));

sep("which makes recursion a one-line tree walk");
function* walk(node) {
  yield node.name;
  for (const child of node.children) {
    yield* walk(child);
  }
}
const tree = {
  name: "root",
  children: [
    { name: "x", children: [{ name: "x1", children: [] }] },
    { name: "y", children: [] },
  ],
};
console.log("depth first     ", JSON.stringify([...walk(tree)]));

sep("and the caller can still send values through the delegation");
function* echo() {
  const v = yield "ready";
  yield `got ${v}`;
}
function* front() {
  yield* echo();
  yield "done";
}
const it = front();
console.log("next()          ", JSON.stringify(it.next()));
console.log("next('ping')    ", JSON.stringify(it.next("ping")));
console.log("next()          ", JSON.stringify(it.next()));
