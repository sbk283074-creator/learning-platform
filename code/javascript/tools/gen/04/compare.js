// < and > compare UTF-16 code units, which is not alphabetical order for
// anything outside ASCII: every capital sorts before every lowercase.
console.log("Z" < "a");
console.log("apple" < "banana");
console.log("apple" < "Apple");

// localeCompare compares the way a reader would.
console.log("apple".localeCompare("banana", "en"));
console.log("Z".localeCompare("a", "en"));

// The default sort uses code-unit order, so it is wrong for numbers held
// as text. A numeric collation is the fix.
console.log(["10", "9", "100"].sort());
console.log(["10", "9", "100"].sort((a, b) => a.localeCompare(b, "en", { numeric: true })));
