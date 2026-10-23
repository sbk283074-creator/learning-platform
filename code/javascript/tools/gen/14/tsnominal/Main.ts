// TypeScript checks the export list, so a misspelled name is caught
// before the module graph is ever linked.
import { subtract } from "./math";

console.log(subtract(5, 2));
