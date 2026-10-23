const path = "/api/v1/users/42";

// Position, presence, and the two ends.
console.log(path.indexOf("v1"), path.indexOf("v2"));
console.log(path.includes("users"), path.includes("admin"));
console.log(path.startsWith("/api"), path.endsWith("42"));

// lastIndexOf searches backwards from the end.
console.log(path.lastIndexOf("/"));

// A missing substring gives -1, which is truthy -- so this branch runs.
console.log(path.indexOf("admin"), Boolean(path.indexOf("admin")));
if (path.indexOf("admin")) console.log("this runs, and it should not");
