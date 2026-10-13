import { aValue } from "./a.js";

export const bValue = "b";

export function fromB() {
  return `fromB sees aValue=${aValue} bValue=${bValue}`;
}
