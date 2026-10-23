// The fix, and a second bug it exposes.  An object literal used as a
// lookup table answers for keys it inherited from Object.prototype.
const sep = (t) => console.log("\n-- " + t);

const COMMANDS = {
  add: (arg) => [`added ${arg}`],
  remove: (arg) => [`removed ${arg}`, "listed"],
  list: () => ["listed"],
  clear: () => ["cleared"],
};

function run(command, arg) {
  const handler = COMMANDS[command];
  if (handler === undefined) {
    return [`unknown command: ${JSON.stringify(command)}`];
  }
  return handler(arg);
}

sep("each command in turn");
for (const [cmd, arg] of [["add", "x"], ["remove", "y"], ["list", null], ["clear", null], ["nope", null]]) {
  console.log(cmd.padEnd(12), "->", run(cmd, arg).join(" | "));
}

sep("but an inherited key is not undefined");
for (const key of ["add", "nope", "constructor", "toString", "hasOwnProperty"]) {
  console.log(key.padEnd(16), "lookup:", typeof COMMANDS[key],
              " hasOwn:", Object.hasOwn(COMMANDS, key));
}

sep("the guard that actually works");
function runSafe(command, arg) {
  if (!Object.hasOwn(COMMANDS, command)) {
    return [`unknown command: ${JSON.stringify(command)}`];
  }
  return COMMANDS[command](arg);
}
for (const cmd of ["add", "constructor", "toString"]) {
  console.log(cmd.padEnd(16), "->", runSafe(cmd, "x").join(" | "));
}

sep("a Map has no prototype chain to inherit from");
const TABLE = new Map([
  ["add", (arg) => [`added ${arg}`]],
  ["list", () => ["listed"]],
]);
console.log('TABLE.get("constructor")'.padEnd(28), TABLE.get("constructor"));
console.log('TABLE.get("add")(  "x")'.padEnd(28), TABLE.get("add")("x").join(" | "));
