// The fix for the pitfall: parse the id, then compare two numbers.
function findUser(id) {
  if (typeof id !== "string") {
    throw new Error(`invalid id: ${JSON.stringify(id) ?? "undefined"}`);
  }
  const n = Number(id);
  if (id.trim() === "" || !Number.isSafeInteger(n)) {
    throw new Error(`invalid id: ${JSON.stringify(id)}`);
  }
  if (n === 0) return { name: "root", role: "admin" };
  return { name: `user ${n}`, role: "member" };
}

const label = (v) => JSON.stringify(v) ?? "undefined";
for (const id of ["", "0", "42", "12px", null, undefined]) {
  try {
    const user = findUser(id);
    console.log(label(id).padEnd(12), "->", user.name, `(${user.role})`);
  } catch (err) {
    console.log(label(id).padEnd(12), "-> rejected:", err.message);
  }
}
