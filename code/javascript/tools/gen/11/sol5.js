// Exercise 5: shadowing, and which binding a name resolves to.
const sep = (t) => console.log("\n-- " + t);

const level = "module";

function readsOuter() {
  return level;
}

function readsInner() {
  let level = "function";
  return level;
}

sep("an inner declaration shadows the module one, for its whole scope");
console.log("readsOuter()      ", readsOuter());
console.log("readsInner()      ", readsInner());
console.log("module level      ", level);

sep("a parameter shadows in the same way");
const who = "module";
function greet(who) {
  return `hello ${who}`;
}
console.log("greet('Ada')      ", greet("Ada"));
console.log("module who        ", who);

sep("a block shadows only inside the block");
{
  let level = "block";
  console.log("inside the block  ", level);
}
console.log("outside it        ", level);

sep("two sibling blocks with one name are two independent bindings");
{
  const shared = "first";
  console.log("block one         ", shared);
}
{
  const shared = "second";
  console.log("block two         ", shared);
}

sep("an inner declaration is invisible to the caller");
function makeReader() {
  const value = "captured";
  return () => value;
}
const reader = makeReader();
console.log("reader()          ", reader());
console.log("typeof value here ", typeof value, "(not in scope)");

sep("and a var redeclaration is allowed where a let one is a syntax error");
var twice = 1;
var twice = 2;
console.log("var twice         ", twice);
console.log("let twice = 1; let twice = 2;   // SyntaxError: Identifier 'twice' has already been declared");
