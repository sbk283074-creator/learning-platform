// NaN is a number-type value meaning "this arithmetic had no numeric
// answer". It is the only value in the language that is not equal to
// itself, which makes it un-findable with ===.
console.log(NaN);
console.log(typeof NaN);
console.log(NaN === NaN, NaN !== NaN);

// Three ordinary ways to make one: a bad division, a bad root, and a
// failed string-to-number conversion.
console.log(0 / 0, Math.sqrt(-1), Number("hello"));

// Object.is is the same-value test. It is true for NaN, and it separates
// +0 from -0, which === does not.
console.log(Object.is(NaN, NaN));

// indexOf uses ===, so it cannot find a NaN; includes uses same-value
// semantics, so it can.
console.log([NaN].indexOf(NaN), [NaN].includes(NaN));

// Number.isNaN asks the right question: is this value the NaN value?
// The global isNaN asks a different one: does this coerce to NaN?
console.log(Number.isNaN(NaN), Number.isNaN("hello"), Number.isNaN(undefined));
console.log(isNaN("hello"), isNaN(undefined), isNaN(""));
