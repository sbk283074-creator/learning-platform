"use strict";

// A string is immutable, and in strict mode an attempt to write through an
// index is an error rather than a silent no-op.
const s = "abc";
s[0] = "X";
console.log(s);
