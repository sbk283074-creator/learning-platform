// The dead zone: a let or const exists from the top of its block, but
// reading it before its line is an error rather than undefined.
const sep = (t) => console.log("\n-- " + t);

sep("the zone is the block, not the line");
function outer() {
  console.log("  typeof inner before its line:", typeofRead());
  function typeofRead() {
    try {
      return typeof inner;
    } catch (err) {
      return `${err.constructor.name}`;
    }
  }
  let inner = 1;
  return inner;
}
console.log("outer() returned", outer());

sep("a shadowed name is in the zone even though the outer one is alive");
const total = 10;
function shadowed() {
  let read;
  try {
    read = total;          // the inner `total` shadows the outer one
  } catch (err) {
    read = `${err.constructor.name}: ${err.message}`;
  }
  let total = 20;
  return `${read} | after its line: ${total}`;
}
console.log("shadowed()      ", shadowed());
console.log("outer total     ", total);

sep("the parameter default is evaluated in the zone of the parameters");
function withDefault(a = b, b = 2) {
  return [a, b];
}
try {
  console.log(withDefault());
} catch (err) {
  console.log("withDefault()   ", `${err.constructor.name}: ${err.message}`);
}
console.log("withDefault(1)  ", JSON.stringify(withDefault(1)));

sep("and a default can read a parameter that was already bound");
function ok(a = 1, b = a + 1) {
  return [a, b];
}
console.log("ok()            ", JSON.stringify(ok()));

sep("which is how the dead zone is avoided -- order matters in the list");
function reversed(a = b + 1, b = 1) {
  return [a, b];
}
try {
  console.log(reversed());
} catch (err) {
  console.log("reversed()      ", `${err.constructor.name}: ${err.message}`);
}

sep("the dead zone is per block, so a nested block gets a fresh one");
let flag = "outer";
{
  try {
    console.log("inner block, before:", flag);
  } catch (err) {
    console.log("inner block, before:", err.constructor.name);
  }
  let flag = "inner";
  console.log("inner block, after: ", flag);
}
console.log("outer is untouched: ", flag);
