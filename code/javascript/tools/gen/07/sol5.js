// Exercise 5: the same feature, impure and pure, and what each makes
// easy to test.
const sep = (t) => console.log("\n-- " + t);

sep("impure: reads the clock and writes to a log");
const log = [];
function stampImpure(text) {
  const line = `${new Date(0).toISOString().slice(11, 19)} ${text}`;
  log.push(line);
  return line;
}
stampImpure("started");
stampImpure("stopped");
console.log("log".padEnd(24), log.join(" | "));

sep("pure: the clock and the sink are arguments");
function stampPure(clock, sink, text) {
  const line = `${clock().toISOString().slice(11, 19)} ${text}`;
  sink(line);
  return line;
}
const lines = [];
const fixedClock = () => new Date(0);
console.log("returned".padEnd(24), stampPure(fixedClock, (l) => lines.push(l), "started"));
console.log("sink".padEnd(24), lines.join(" | "));

sep("and the pure one is testable without a log or a clock");
const seen = [];
stampPure(() => new Date(5000), (l) => seen.push(l), "half past");
console.log("seen".padEnd(24), seen.join(" | "));
console.log("lines untouched".padEnd(24), lines.length);
