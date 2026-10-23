const s = "abc";

// Three ways to read a character, with three different edge behaviours.
console.log(s[0], s[3]);
console.log(s.charAt(0), JSON.stringify(s.charAt(3)));
console.log(s.at(0), s.at(-1), s.at(3));

// Bracket notation and charAt() cannot count from the end. at() can.
console.log(s[s.length - 1], s.at(-1));
