// Exercise 3: fizzbuzz, and why the order of the tests matters.
function fizzbuzz(n) {
  const out = [];
  for (let i = 1; i <= n; i += 1) {
    if (i % 15 === 0) out.push("FizzBuzz");
    else if (i % 3 === 0) out.push("Fizz");
    else if (i % 5 === 0) out.push("Buzz");
    else out.push(String(i));
  }
  return out;
}
console.log(fizzbuzz(15).join(" "));
