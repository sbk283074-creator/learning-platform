// The conversions that the == table is built out of.  Number() on an
// object goes through its string form first, which is why [] behaves
// like "" and [7] behaves like "7".
const rows = [
  ['Number("")', Number("")],
  ['Number(" ")', Number(" ")],
  ['Number("0x10")', Number("0x10")],
  ['Number("12px")', Number("12px")],
  ["Number(null)", Number(null)],
  ["Number(undefined)", Number(undefined)],
  ["Number([])", Number([])],
  ["Number([7])", Number([7])],
  ["Number([1,2])", Number([1, 2])],
  ["String([])", JSON.stringify(String([]))],
  ["String([1,2])", JSON.stringify(String([1, 2]))],
  ["String({})", JSON.stringify(String({}))],
];

for (const [label, value] of rows) {
  console.log(label.padEnd(20), String(value));
}
