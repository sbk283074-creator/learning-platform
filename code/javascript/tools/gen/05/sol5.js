// Exercise 5: a flag parser that refuses anything it does not recognise.
function parseFlag(name, value) {
  if (value === "true") return true;
  if (value === "false") return false;
  throw new Error(`${name}: expected "true" or "false", got ${JSON.stringify(value)}`);
}

for (const value of ["true", "false", "0", "1", ""]) {
  try {
    console.log(JSON.stringify(value).padEnd(10), "->", parseFlag("DEBUG", value));
  } catch (err) {
    console.log(JSON.stringify(value).padEnd(10), "-> rejected:", err.message);
  }
}
