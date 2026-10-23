// "é" can be written two ways: one code point (U+00E9), or "e" followed by
// a combining acute accent (U+0301). They look identical and are not equal.
const composed = "\u00e9";
const decomposed = "e\u0301";

console.log(composed.length, decomposed.length);
console.log(composed === decomposed);

// normalize() puts both into the same form, and then they are equal.
// NFC composes, NFD decomposes; the rule is to normalise both sides.
console.log(composed.normalize("NFC") === decomposed.normalize("NFC"));
console.log(decomposed.normalize("NFC").length);
console.log(composed.normalize("NFD").length);

// Case conversion is not length-preserving either: the German eszett
// uppercases into two characters.
console.log("ß".toUpperCase(), "ß".toUpperCase().length);
