// Exercise 4: parse a decimal price string into whole cents, without ever
// doing floating-point arithmetic on the value. Splitting the string and
// working in integers is what makes this exact.
function parseMoney(text) {
  const m = /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(text.trim());
  if (m === null) throw new Error(`not a price: ${text}`);
  const [, sign, whole, frac = ""] = m;
  const cents = Number(whole) * 100 + Number(frac.padEnd(2, "0"));
  return sign === "-" ? -cents : cents;
}

console.log(parseMoney("19.99"));
console.log(parseMoney("4.9"));
console.log(parseMoney("25"));
console.log(parseMoney("-0.05"));
console.log(parseMoney("19.99") + parseMoney("4.99") + parseMoney("25"));
