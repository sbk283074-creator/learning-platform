// Exercise 5: case- and accent-insensitive comparison. Normalise first,
// then fold case, then compare.
function fold(text) {
  return text.normalize("NFC").toLowerCase();
}

console.log(fold("Café") === fold("café"));
console.log(fold("CAFÉ") === fold("cafe\u0301"));

// Not everything folds. The eszett lowercases to itself, so "Straße" and
// "Strasse" stay different -- while toUpperCase() would have expanded it.
console.log(fold("Straße") === fold("strasse"));
console.log("Straße".toUpperCase());
