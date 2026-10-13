// Exercise 5: await, sequential against concurrent, and the error story.
const sep = (t) => console.log("\n-- " + t);

// A "task" that resolves after one microtask, so the ordering is fixed
// and the transcript contains no timing values.
const task = (name) =>
  Promise.resolve().then(() => {
    console.log(`  ran ${name}`);
    return name;
  });

async function sequential() {
  const a = await task("a");
  const b = await task("b");
  return `${a}${b}`;
}

async function concurrent() {
  const [a, b] = await Promise.all([task("a"), task("b")]);
  return `${a}${b}`;
}

async function boom() {
  throw new Error("nope");
}

(async () => {
  sep("sequential: the second task starts only after the first resolves");
  console.log("  result", await sequential());

  sep("concurrent: both are started, then awaited together");
  console.log("  result", await concurrent());

  sep("an async function returns a promise, and a throw becomes a rejection");
  const p = boom();
  console.log("  returns a promise", p instanceof Promise);
  console.log("  caught:", await p.catch((err) => err.message));

  sep("and try/catch around await catches it like any other error");
  try {
    await boom();
  } catch (err) {
    console.log("  recovered from", err.message);
  }

  sep("Promise.all rejects on the first failure; allSettled never rejects");
  const settled = await Promise.allSettled([task("c"), boom()]);
  console.log("  statuses", JSON.stringify(settled.map((s) => s.status)));
})();
