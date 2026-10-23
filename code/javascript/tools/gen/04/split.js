// split and join are inverses for a simple separator. Note the empty
// string between the two commas -- split does not drop empty fields.
console.log("a,b,,c".split(","));
console.log("a,b,,c".split(",").join("|"));

// A second argument caps the number of pieces, not the length.
console.log("a,b,,c".split(",", 2));

// replace() takes a string or a regex and replaces the FIRST match.
// replaceAll() replaces every one, and a /g regex does the same.
console.log("a-b-c".replace("-", "+"));
console.log("a-b-c".replaceAll("-", "+"));
console.log("a1b2".replace(/\d/g, "#"));
