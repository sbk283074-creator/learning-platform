// === and the rule that Map, Set and includes use are not the same rule.
// The difference is visible only for NaN and for -0.
const rows = [
  ["[NaN].indexOf(NaN)", [NaN].indexOf(NaN)],
  ["[NaN].includes(NaN)", [NaN].includes(NaN)],
  ["new Set([NaN]).has(NaN)", new Set([NaN]).has(NaN)],
  ["new Map([[NaN, 1]]).get(NaN)", new Map([[NaN, 1]]).get(NaN)],
  ["new Set([-0]).has(0)", new Set([-0]).has(0)],
  ["[0].indexOf(-0)", [0].indexOf(-0)],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(30), value);
}
