// Exercise 3: reverse without splitting characters.
function reverse(text) {
  return [...text].reverse().join("");
}

console.log(reverse("hello"));
console.log(reverse("a👍b"));

// Code points are not graphemes. A combining accent is its own code point,
// so reversing by code point moves it to the front of the word and the
// accent lands on the wrong letter. Printed as code points, because the
// broken form is hard to see in a terminal.
const accented = "cafe\u0301";
const hex = (t) => [...t].map((c) => c.codePointAt(0).toString(16)).join(" ");

console.log(hex(accented));
console.log(hex(reverse(accented)));
