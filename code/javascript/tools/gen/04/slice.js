const s = "abcdef";

// slice() accepts negative indices, counted from the end.
console.log(s.slice(2), s.slice(2, 4), s.slice(-2));

// substring() does not: a negative index is clamped to 0.
console.log(s.substring(2), s.substring(2, 4), s.substring(-2));

// And when the arguments are the wrong way round the two disagree
// completely: slice returns nothing, substring swaps them.
console.log(JSON.stringify(s.slice(4, 2)), JSON.stringify(s.substring(4, 2)));
