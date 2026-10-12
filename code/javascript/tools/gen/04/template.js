const name = "Ada";
const n = 3;

// A template literal interpolates any expression and can span lines.
const greeting = `Hello, ${name}. You have ${n * 2} messages.`;
console.log(greeting);

const report = `
name: ${name}
count: ${n}
`;
console.log(JSON.stringify(report));

// A tagged template receives the literal parts and the values separately.
// That split is how a library escapes or formats interpolated input,
// and it is what makes template tags safe for SQL and HTML.
function tag(strings, ...values) {
  return strings
    .map((part, i) => (i < values.length ? part + `<${values[i]}>` : part))
    .join("");
}
console.log(tag`Hello, ${name}. You have ${n * 2} messages.`);
