// Indexing a string can be undefined, because the string might be empty.
// --noUncheckedIndexedAccess makes the checker say so instead of assuming
// that every index holds a character.
const s: string = "abc";
const c: string = s[0];
console.log(c);
