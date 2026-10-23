// Shadowing: which binding a name resolves to, and how far that reaches.
const sep = (t) => console.log("\n-- " + t);

const level = "module";

function readsOuter() {
  return level;                    // nothing local named `level`
}

function readsInner() {
  let level = "function";          // shadows the module binding
  return level;
}

sep("a local shadows the module name, but only inside its function");
console.log("readsOuter()     ", readsOuter());
console.log("readsInner()     ", readsInner());
console.log("module level     ", level);

sep("a parameter shadows a module name in the same way");
const who = "module";
function greet(who) {
  return `hello ${who}`;
}
console.log("greet('Ada')     ", greet("Ada"));
console.log("module who       ", who);

sep("a block shadows for the whole block, and only that block");
{
  let level = "block";
  console.log("inside the block ", level);
}
console.log("outside it       ", level);

sep("two sibling blocks with the same name are two bindings");
{
  let shared = "first";
  console.log("block one        ", shared);
}
{
  let shared = "second";
  console.log("block two        ", shared);
}

sep("an inner declaration is not visible to the caller");
function makeReader() {
  const value = "captured";
  return () => value;
}
const reader = makeReader();
console.log("reader()         ", reader());
console.log("typeof value     ", typeof value, "(not in scope here)");
console.log("typeof reader    ", typeof reader, "(this one is)");

sep("a var redeclaration is allowed; a let redeclaration is a syntax error");
var twice = 1;
var twice = 2;
console.log("var twice        ", twice);
// let once = 1; let once = 2;    // SyntaxError: Identifier 'once' has already been declared

sep("and a shadowing declaration of the same name as a var in the same scope is an error too");
// function f() { let x = 1; var x = 2; }   // SyntaxError, not a shadow
console.log("this is a parse error, so it is written as a comment");
