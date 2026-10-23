// Exercise 2: a default that fires on undefined, and the two ways to
// get a fallback that also fires on null.
function withDefault(x = "dflt") {
  return x;
}
function withOr(x) {
  return x || "dflt";
}
function withNullish(x) {
  return x ?? "dflt";
}

const cases = [["undefined", undefined], ["null", null], ['""', ""], ["0", 0], ["false", false]];
console.log("value".padEnd(12), "= dflt".padEnd(10), "||".padEnd(10), "??");
for (const [label, v] of cases) {
  console.log(
    label.padEnd(12),
    JSON.stringify(withDefault(v)).padEnd(10),
    JSON.stringify(withOr(v)).padEnd(10),
    JSON.stringify(withNullish(v))
  );
}
