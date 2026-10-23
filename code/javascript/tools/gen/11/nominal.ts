// The same typo as the worked bug, in TypeScript.  The checker rejects
// the undeclared name outright, so it never becomes a wrong answer.
const LIMIT = 100;

function check(n: number): string {
  if (n > limit) {
    return "too big";
  }
  return "ok";
}

console.log(check(1000));
