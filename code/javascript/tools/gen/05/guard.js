// An id from a query string or a path segment is always text, and a
// missing one is the empty string rather than undefined.
function findUser(id) {
  if (id == 0) {
    return { name: "root", role: "admin" };
  }
  return { name: `user ${id}`, role: "member" };
}

const label = (v) => JSON.stringify(v) ?? "undefined";
for (const id of ["", "0", "42", null, undefined]) {
  const user = findUser(id);
  console.log(label(id).padEnd(12), "->", user.name, `(${user.role})`);
}
