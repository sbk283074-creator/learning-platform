import { aValue } from "./a.js";

export const bValue = "b";

// a.js has not reached its own `aValue` line yet, so this binding is in
// its dead zone.  Reading it here is a ReferenceError.
export const bSummary = `b.js evaluated with aValue=${aValue}`;
