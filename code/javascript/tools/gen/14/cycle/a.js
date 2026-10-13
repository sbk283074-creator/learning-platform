import { bValue, fromB } from "./b.js";

export const aValue = "a";

export function fromA() {
  return `fromA sees aValue=${aValue} bValue=${bValue}`;
}

export function askB() {
  return fromB();
}
