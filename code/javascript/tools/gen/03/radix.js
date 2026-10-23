// toString takes a radix, which makes base conversion a one-liner.
console.log((255).toString(16));
console.log((255).toString(2));
console.log((255).toString(36));
console.log((0.5).toString(2));

// parseInt is the inverse, and a round trip through base 36 is how short
// URL-safe identifiers are usually made.
console.log(parseInt("ff", 16), parseInt("11111111", 2), parseInt("73", 36));

// Past 1e21 the default printing switches to exponential form. That is a
// display decision -- but this value is also far above 2^53, so the double
// has genuinely been rounded, and toFixed(0) does not expand it back.
console.log(1e21);
console.log(123456789012345678901234567890);
console.log((123456789012345678901234567890).toFixed(0));
