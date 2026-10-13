// Closing a generator early: return(), throw(), and the finally that
// makes cleanup reliable.
const sep = (t) => console.log("\n-- " + t);

const log = [];
function* resource() {
  log.push("acquire");
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    log.push("release");
  }
}

sep("return() stops the generator and runs the finally block");
const it = resource();
console.log("next()            ", JSON.stringify(it.next()));
console.log("return('stopped') ", JSON.stringify(it.return("stopped")));
console.log("log               ", JSON.stringify(log));

sep("a break in for..of calls return() for you");
log.length = 0;
for (const v of resource()) {
  log.push(`saw ${v}`);
  if (v === 1) break;
}
console.log("log               ", JSON.stringify(log));

sep("an exception thrown in from outside also runs the finally");
log.length = 0;
const it2 = resource();
it2.next();
try {
  it2.throw(new Error("from the caller"));
} catch (err) {
  console.log("caught            ", `${err.constructor.name}: ${err.message}`);
}
console.log("log               ", JSON.stringify(log));

sep("but a generator that catches it can keep going");
function* resilient() {
  try {
    yield 1;
    yield 2;
  } catch (err) {
    yield `recovered from ${err.message}`;
  } finally {
    log.push("resilient released");
  }
}
log.length = 0;
const it3 = resilient();
it3.next();
console.log("throw()           ", JSON.stringify(it3.throw(new Error("boom"))));
console.log("then next()       ", JSON.stringify(it3.next()));
console.log("log               ", JSON.stringify(log));

sep("an error thrown in the loop body closes the generator too");
log.length = 0;
function* simple() {
  try {
    yield 1;
    yield 2;
  } finally {
    log.push("simple released");
  }
}
try {
  for (const v of simple()) {
    if (v === 1) throw new Error("body failed");
  }
} catch (err) {
  console.log("body error        ", err.message);
}
console.log("log               ", JSON.stringify(log), "(closed on the way out)");
