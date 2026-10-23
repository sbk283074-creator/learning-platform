// Exercise 5: rewrite the fallthrough switch as a return-per-case.
function bucket(n) {
  switch (n) {
    case 1:
      return "one,two,three";
    case 2:
      return "two,three";
    case 3:
      return "three";
    default:
      return "many";
  }
}
for (const n of [1, 2, 3, 9]) {
  console.log(String(n).padEnd(4), "->", bucket(n));
}
