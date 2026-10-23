// Exercise 1: check the predictions rather than trusting them.
function check(label, value, expected) {
  const actual = Boolean(value);
  console.log(actual === expected ? "ok   " : "WRONG", label.padEnd(10), actual);
}

check("0", 0, false);
check("-0", -0, false);
check("0n", 0n, false);
check('""', "", false);
check("NaN", NaN, false);
check("null", null, false);
check('"0"', "0", true);
check('" "', " ", true);
check("[]", [], true);
check("{}", {}, true);
