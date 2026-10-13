// Exercise 3: the dead zone, from three directions.
const sep = (t) => console.log("\n-- " + t);

sep("typeof is not a safe probe for a let");
function probe() {
  try {
    return typeof notYet;
  } catch (err) {
    return `${err.constructor.name}: ${err.message}`;
  }
  let notYet = 1;
}
console.log("typeof a let in its zone", probe());
console.log("typeof an undeclared name", typeof neverDeclared);

sep("an initialiser cannot read its own binding");
function selfRef() {
  try {
    // eslint-disable-next-line no-use-before-define
    return self;
  } catch (err) {
    return err.constructor.name;
  }
  let self = "value";
}
console.log("let x = x (via a helper)", selfRef());
var v = typeof v;
console.log("var x = x                ", v);

sep("a parameter default is evaluated in the parameter scope");
function ordered(a = 1, b = a + 1) {
  return [a, b];
}
console.log("ordered()                ", JSON.stringify(ordered()));
function reversed(a = b + 1, b = 1) {
  return [a, b];
}
try {
  reversed();
} catch (err) {
  console.log("reversed()               ", `${err.constructor.name}: ${err.message}`);
}

sep("the zone is the block, so a nested block gets a fresh one");
const outer = "module";
{
  const inner = "block";
  console.log("inner block sees its own ", inner);
  console.log("and the outer one too    ", outer);
}
console.log("outer is untouched       ", outer);

sep("and the zone ends at the declaration, not at the end of the block");
function afterDecl() {
  let x = 1;
  {
    x += 1;
    const y = x;
    return `${x} ${y}`;
  }
}
console.log("after its line           ", afterDecl());
