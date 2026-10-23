// The abstract equality algorithm, exercised.  Every row is a real
// comparison, not a description of one.
const rows = [
  ["null == undefined", null == undefined],
  ["null == 0", null == 0],
  ["undefined == 0", undefined == 0],
  ["null == false", null == false],
  ['0 == ""', 0 == ""],
  ['0 == "0"', 0 == "0"],
  ['"" == "0"', "" == "0"],
  ['false == "0"', false == "0"],
  ['false == "false"', false == "false"],
  ['"1" == 1', "1" == 1],
  ['" 1 " == 1', " 1 " == 1],
  ['"1e2" == 100', "1e2" == 100],
  ['"abc" == 0', "abc" == 0],
  ["[] == false", [] == false],
  ["[1] == 1", [1] == 1],
  ["[null] == 0", [null] == 0],
  ["[] == ![]", [] == ![]],
  ["NaN == NaN", NaN == NaN],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(20), value);
}
