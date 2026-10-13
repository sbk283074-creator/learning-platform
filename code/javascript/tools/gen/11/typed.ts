// Scope and types together: narrowing is per-block, and `let` widens
// where `const` keeps the literal.
type Level = "debug" | "info" | "warn";

function describe(level: Level): string {
  switch (level) {
    case "debug": {
      const label = "verbose";
      return `${level}: ${label}`;
    }
    case "info": {
      const label = "normal";
      return `${level}: ${label}`;
    }
    case "warn":
      return `${level}: attention`;
  }
}

// `as const` gives a readonly tuple of literal types, not string[].
const levels = ["debug", "info", "warn"] as const;
console.log(levels.map(describe).join(" | "));

// A closure keeps the binding, so it sees a later reassignment.
let current: Level = "info";
const reader = (): Level => current;
current = "warn";
console.log("reader() after reassignment:", reader());

// `let` widens to string; `const` keeps the literal "debug".
let widened = "debug";
const kept = "debug";

const isLevel = (s: string): s is Level =>
  s === "debug" || s === "info" || s === "warn";

function takes(level: Level): string {
  return level.toUpperCase();
}

console.log("kept is assignable directly:", takes(kept));
console.log("widened needs a check:", isLevel(widened) ? takes(widened) : "not a level");

// A block is its own scope for narrowing too.
{
  const only: Level = "debug";
  console.log("inside the block:", takes(only));
}

// noUnusedLocals is the checker's version of the linter rule: an unused
// local is a compile error, not a warning.
console.log("every local in this file is read somewhere");
