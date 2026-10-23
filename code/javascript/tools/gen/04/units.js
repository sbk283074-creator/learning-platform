// A JavaScript string is a sequence of UTF-16 code units. `length` counts
// those -- not characters, and not Unicode code points.
const ascii = "hello";
const emoji = "👍";

console.log(ascii.length);
console.log(emoji.length);

// The emoji is one character to you and one code point to Unicode. It is
// two code units, because its code point is above U+FFFF.
console.log(emoji.codePointAt(0) > 0xffff);
console.log([...emoji].length);

// So `length` is the wrong number for a character counter, and `split("")`
// is the wrong way to walk a string.
console.log(emoji.split("").length);
