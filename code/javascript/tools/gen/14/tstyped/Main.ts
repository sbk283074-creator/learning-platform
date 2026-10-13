import { add, format, ZERO, type Money } from "./money";

const price: Money = { amount: 12.5, currency: "GBP" };
const shipping: Money = { amount: 3, currency: "GBP" };

const total = add(add(ZERO, price), shipping);
console.log("total", format(total));

// The exported interface is usable as a type without a second import.
function isZero(m: Money): boolean {
  return m.amount === 0;
}
console.log("isZero(ZERO)", isZero(ZERO));

// The union in the type is enforced at the boundary, not just at the
// definition site.
const usd: Money = { amount: 1, currency: "USD" };
try {
  add(price, usd);
} catch (err) {
  console.log("mixed currencies", `${(err as Error).constructor.name}: ${(err as Error).message}`);
}
