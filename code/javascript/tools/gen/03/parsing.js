// Number() converts a whole string or gives up. It trims whitespace and
// understands the usual numeric prefixes.
console.log(Number("42"), Number("  42  "), Number("42px"));
console.log(Number(""), Number(" "), Number("0x1f"), Number("1e3"));

// parseInt and parseFloat read as far as they can and then stop, which is
// a different contract: a valid prefix is enough to succeed.
console.log(parseInt("42px"), parseFloat("3.5rem"), parseFloat("1e3"));
console.log(parseInt("0x1f"), parseInt("1f", 16), parseInt("11111111", 2));

// Always pass the radix. Without it a leading 0x means hex and everything
// else is decimal -- a rule that is easy to misremember, and the reason
// the second argument is not optional in careful code.
console.log(parseInt("08"), parseInt("08", 8), parseInt("08", 10));
