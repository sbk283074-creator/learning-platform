// for..of needs a method the checker can see.  A plain object has none.
const obj = { a: 1, b: 2 };

for (const value of obj) {
  console.log(value);
}
