// Exercise 4: currying, which is partial application one argument at a
// time rather than in a block.
const curry = (fn) => {
  const arity = fn.length;
  const build = (got) => (arg) =>
    got.length + 1 >= arity ? fn(...got, arg) : build([...got, arg]);
  return build([]);
};

const add3 = curry((a, b, c) => a + b + c);
console.log("add3(1)(2)(3)".padEnd(26), add3(1)(2)(3));
console.log("add3(10)(20)(30)".padEnd(26), add3(10)(20)(30));

const tag = curry((prefix, glue, parts) => prefix + parts.join(glue));
console.log("tag('> ')(', ')([1,2])".padEnd(26), tag("> ")(", ")([1, 2]));

// The arity comes from fn.length, so a rest parameter breaks it.
const restSum = curry((...nums) => nums.reduce((a, b) => a + b, 0));
console.log("restSum.length (a rest param)".padEnd(30), ((...nums) => nums).length);
console.log("restSum(1, 2, 3)".padEnd(30), restSum(1, 2, 3));
console.log("typeof the result".padEnd(30), typeof restSum(1, 2, 3));
