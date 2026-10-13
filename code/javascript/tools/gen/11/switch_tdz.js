// The pitfall: a `let` inside one `case` is scoped to the whole `switch`
// block, so an *earlier* case sits inside its dead zone -- even when an
// outer binding of the same name is perfectly readable.
const sep = (t) => console.log("\n-- " + t);

const label = "outer";

function pick(n) {
  switch (n) {
    case 1:
      return `case 1 sees ${label}`;    // the outer binding?  Read on.
    case 2:
      let label = "inner";              // scoped to the whole switch block
      return `case 2 sees ${label}`;
  }
}

sep("an earlier case is in the dead zone of a later case's let");
try {
  console.log("pick(1)      ", pick(1));
} catch (err) {
  console.log("pick(1)      ", `${err.constructor.name}: ${err.message}`);
}
console.log("pick(2)      ", pick(2));
console.log("outer label  ", label);

sep("braces per case is the fix -- each case gets its own scope");
function pickFixed(n) {
  switch (n) {
    case 1: {
      return `case 1 sees ${label}`;
    }
    case 2: {
      let label = "inner";
      return `case 2 sees ${label}`;
    }
  }
}
console.log("pickFixed(1) ", pickFixed(1));
console.log("pickFixed(2) ", pickFixed(2));
