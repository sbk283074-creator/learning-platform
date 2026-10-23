// switch compares with ===, falls through without break, and takes the
// first matching case in source order.
const sep = (t) => console.log("\n-- " + t);

function kind(v) {
  switch (v) {
    case 1:
      return "number 1";
    case "1":
      return "string 1";
    default:
      return "neither";
  }
}
sep("strict, and the default is a position not a fallback");
for (const v of [1, "1", true, 1.0]) {
  console.log(JSON.stringify(v).padEnd(8), "->", kind(v));
}

sep("fallthrough: no break means keep going");
function bucket(n) {
  const out = [];
  switch (n) {
    case 1:
      out.push("one");
    case 2:
      out.push("two");
    case 3:
      out.push("three");
      break;
    default:
      out.push("many");
  }
  return out.join(",");
}
for (const n of [1, 2, 3, 9]) {
  console.log(String(n).padEnd(4), "->", bucket(n));
}

sep("grouped cases share one body");
function isWeekend(day) {
  switch (day) {
    case "sat":
    case "sun":
      return true;
    default:
      return false;
  }
}
for (const d of ["mon", "sat", "sun"]) {
  console.log(d.padEnd(6), "->", isWeekend(d));
}
