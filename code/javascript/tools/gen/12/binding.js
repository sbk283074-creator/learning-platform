// A closure captures the *binding*, not the value it held at the time.
// That is the single most surprising thing about them.
const sep = (t) => console.log("\n-- " + t);

sep("the closure sees the later value");
let greeting = "hello";
const say = () => greeting;
console.log("before  ", say());
greeting = "goodbye";
console.log("after   ", say());

sep("a parameter is a binding too, so it is captured, not copied");
function tagger(prefix) {
  return (s) => `${prefix}${s}`;
}
const t = tagger("> ");
console.log("t('x')  ", t("x"));
// there is no way to change `prefix` from outside -- that is the point

sep("and an object is captured by reference, so a mutation shows through");
function totaler(items) {
  return () => items.reduce((acc, n) => acc + n, 0);
}
const items = [1, 2];
const total = totaler(items);
console.log("total() ", total());
items.push(3);
console.log("after the caller pushed 3, total()", total());

sep("the fix is to copy at the moment the closure is created");
function totalerCopy(items) {
  const own = [...items];            // the snapshot is taken here
  return () => own.reduce((acc, n) => acc + n, 0);
}
const frozenTotal = totalerCopy(items);
items.push(4);
console.log("items is now      ", JSON.stringify(items));
console.log("total() shared    ", total());
console.log("frozenTotal() copy", frozenTotal());

sep("the same holds for a config object passed to a factory");
function makeValidator(rules) {
  return (v) => rules.every((r) => r(v));
}
const rules = [(v) => v > 0];
const valid = makeValidator(rules);
const validCopy = makeValidator([...rules]);      // snapshot taken here
console.log("valid(5)          ", valid(5));
console.log("valid(-5)         ", valid(-5));
console.log("validCopy(50)     ", validCopy(50));

rules.push((v) => v < 10);
console.log("after the caller pushed a second rule:");
console.log("  valid(50)       ", valid(50), "(the shared array changed under it)");
console.log("  validCopy(50)   ", validCopy(50), "(the snapshot did not)");

sep("a closure over a `const` binding cannot be reassigned, which is a useful guard");
const config = { debug: false };
const readDebug = () => config.debug;
config.debug = true;
console.log("readDebug() after the field changed", readDebug());
