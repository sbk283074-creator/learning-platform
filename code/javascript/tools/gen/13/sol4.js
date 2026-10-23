// Exercise 4: stopping a generator, and the cleanup that has to run.
const sep = (t) => console.log("\n-- " + t);

const events = [];

function* tracked(name) {
  events.push(`${name}: open`);
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    events.push(`${name}: close`);
  }
}

sep("return() ends the generator and runs the finally block");
const it = tracked("manual");
console.log("next()      ", JSON.stringify(it.next()));
console.log("return()    ", JSON.stringify(it.return("stopped")));
console.log("events      ", JSON.stringify(events));

sep("break inside for..of does the same without calling return()");
events.length = 0;
for (const v of tracked("break")) {
  events.push(`saw ${v}`);
  if (v === 1) break;
}
console.log("events      ", JSON.stringify(events));

sep("an exception from the caller also runs the finally");
events.length = 0;
const it2 = tracked("thrown");
it2.next();
try {
  it2.throw(new Error("from outside"));
} catch (err) {
  console.log("caught      ", `${err.constructor.name}: ${err.message}`);
}
console.log("events      ", JSON.stringify(events));

sep("a generator that catches it can carry on instead");
events.length = 0;
function* resilient() {
  try {
    yield 1;
    yield 2;
  } catch (err) {
    yield `caught ${err.message}`;
  } finally {
    events.push("resilient: close");
  }
}
const it3 = resilient();
it3.next();
console.log("throw()     ", JSON.stringify(it3.throw(new Error("boom"))));
console.log("next()      ", JSON.stringify(it3.next()));
console.log("events      ", JSON.stringify(events));

sep("and a throw in the loop body closes it on the way out");
events.length = 0;
try {
  for (const v of tracked("body")) {
    if (v === 1) throw new Error("body failed");
  }
} catch (err) {
  console.log("body error  ", err.message);
}
console.log("events      ", JSON.stringify(events));
