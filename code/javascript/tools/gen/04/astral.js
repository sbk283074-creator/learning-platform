const rocket = "🚀";

// Indexing and charCodeAt read code units, so the "first character" is
// really the first half of one.
console.log(rocket.length);
console.log(rocket.charCodeAt(0).toString(16));
console.log(rocket.charCodeAt(1).toString(16));

// codePointAt reads the pair and returns the real code point.
console.log(rocket.codePointAt(0).toString(16));

// Spreading and for..of iterate code points, not code units.
console.log([...rocket].length);

let count = 0;
for (const ch of rocket) {
  count += 1;
  console.log(ch === rocket, ch.codePointAt(0).toString(16));
}
console.log(count);
