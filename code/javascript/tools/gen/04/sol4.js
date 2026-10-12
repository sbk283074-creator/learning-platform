// Exercise 4: the indexOf-in-an-if bug. A missing substring gives -1, and
// -1 is truthy, so the test passes exactly when it should fail.
const path = "/api/v1/users";

console.log(path.indexOf("/admin"), Boolean(path.indexOf("/admin")));

if (path.indexOf("/admin")) console.log("this runs, and it should not");

// Both of these are correct.
if (path.includes("/admin")) console.log("this does not run");
if (path.indexOf("/admin") >= 0) console.log("neither does this");
