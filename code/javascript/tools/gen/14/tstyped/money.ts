// A typed module: the exported names carry their types across the
// boundary, so the importer gets inference without importing the types.
export interface Money {
  readonly amount: number;
  readonly currency: "GBP" | "USD";
}

export const ZERO: Money = { amount: 0, currency: "GBP" };

export function add(a: Money, b: Money): Money {
  if (a.currency !== b.currency) {
    throw new TypeError(`cannot add ${a.currency} to ${b.currency}`);
  }
  return { amount: a.amount + b.amount, currency: a.currency };
}

export function format(m: Money): string {
  const symbol = m.currency === "GBP" ? "£" : "$";
  return `${symbol}${m.amount.toFixed(2)}`;
}
