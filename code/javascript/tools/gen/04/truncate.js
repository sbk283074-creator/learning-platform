// A notification preview is capped at 40 characters before it is stored.
const message = "a".repeat(39) + "👍" + " and the rest";
const preview = message.slice(0, 40);

console.log(message.length);
console.log(preview.length);

// The last code unit is a high surrogate with no partner. It is not a
// character, and the string is not valid text any more.
console.log(preview.charCodeAt(39).toString(16));
console.log(preview.isWellFormed());
console.log(JSON.stringify(preview));

// Encoding it to UTF-8 replaces the orphan with three bytes of U+FFFD.
console.log(Buffer.from(preview, "utf8").length);
