// Exercise 2: code points against UTF-8 bytes. Three different numbers for
// the same string, and only one of them is what you usually want.
function charCount(text) {
  return [...text].length;
}
function byteLength(text) {
  return Buffer.byteLength(text, "utf8");
}

for (const s of ["hello", "héllo", "hello👍"]) {
  console.log(JSON.stringify(s), s.length, charCount(s), byteLength(s));
}
