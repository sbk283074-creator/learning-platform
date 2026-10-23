// A command dispatcher written the obvious way.  Every command is a
// string, and the switch is missing a break in exactly one place.
const sep = (t) => console.log("\n-- " + t);

function run(command, arg) {
  const log = [];
  switch (command) {
    case "add":
      log.push(`added ${arg}`);
      break;
    case "remove":
      log.push(`removed ${arg}`);
    case "list":
      log.push("listed");
      break;
    case "clear":
      log.push("cleared");
      break;
    default:
      log.push(`unknown command: ${JSON.stringify(command)}`);
  }
  return log;
}

sep("each command in turn");
for (const [cmd, arg] of [["add", "x"], ["remove", "y"], ["list", null], ["clear", null], ["nope", null]]) {
  console.log(cmd.padEnd(8), "->", run(cmd, arg).join(" | "));
}
