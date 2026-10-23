import { bValue } from "./b.js";

export const aValue = "a";

// This reads bValue at the top level, which is fine: b.js finished before
// a.js's body continued.
export const aSummary = `a.js evaluated with bValue=${bValue}`;
