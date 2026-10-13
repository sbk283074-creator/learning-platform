// Exercise 2: two correct spellings, and the bug for contrast.
const path = "/api/v1/users/42";

console.log("indexOf".padEnd(12), path.indexOf("/admin"));
console.log("form A".padEnd(12), path.indexOf("/admin") >= 0);
console.log("form B".padEnd(12), path.includes("/admin"));
console.log("the bug".padEnd(12), Boolean(path.indexOf("/admin")));
