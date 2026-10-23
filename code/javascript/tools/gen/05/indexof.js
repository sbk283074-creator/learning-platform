// Chapter 4 met this bug.  Here is the reason it happens: -1 is not a
// missing value, it is a number, and every number except zero is truthy.
const path = "/api/v1/users/42";
const at = path.indexOf("admin");

console.log("indexOf".padEnd(22), at);
console.log("Boolean(at)".padEnd(22), Boolean(at));
console.log("includes".padEnd(22), path.includes("admin"));

if (at) {
  console.log("the admin branch runs");
}
