// switch compares its cases with ===, not with ==.  That difference is
// visible in exactly one place here: `true`.
function kind(value) {
  switch (value) {
    case 1:
      return "number 1";
    case "1":
      return "string 1";
    default:
      return "neither";
  }
}

for (const value of [1, "1", true, 1.0]) {
  console.log(JSON.stringify(value).padEnd(10), "->", kind(value));
}
console.log("true == 1".padEnd(10), "->", true == 1);
console.log("true === 1".padEnd(10), "->", true === 1);
