// padStart and padEnd fill to a target length. A string that is already
// long enough is returned unchanged.
console.log("7".padStart(3, "0"));
console.log("42".padStart(5, "0"));
console.log("42".padEnd(5, "."));
console.log("12345".padStart(3, "0"));

// repeat, and the three trims.
console.log("ab".repeat(3));
console.log(JSON.stringify("  hi  ".trim()));
console.log(JSON.stringify("  hi  ".trimStart()), JSON.stringify("  hi  ".trimEnd()));
