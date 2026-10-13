// async and await do not add a second concurrency model.  They are the
// promise chain, written so it reads top to bottom.  Everything here is
// awaited in order, so the transcript reads in the order it is written.
//
// A bare .js file is CommonJS, where top-level await is a syntax error,
// so the whole thing runs inside one async function.
const sep = (t) => console.log("\n-- " + t);

async function withAwait() {
  console.log("  f: before await");
  await null;                       // suspends, and resumes in a microtask
  console.log("  f: after await");
  return "f result";
}

function withThen() {
  console.log("  g: before then");
  return Promise.resolve(null)
    .then(() => console.log("  g: after then"))
    .then(() => "g result");
}

async function plain() {
  return 42;
}

async function failing() {
  throw new Error("rejected, not thrown");
}

async function guarded() {
  try {
    await failing();
  } catch (err) {
    return `recovered from ${err.message}`;
  }
}

process.on("unhandledRejection", (reason) => {
  console.log("  unhandledRejection:", reason.message);
});

(async () => {
  sep("await suspends the function, not the program");
  console.log("before calling f");
  const p = withAwait();
  console.log("after calling f, before awaiting");
  console.log("  resolved:", await p);

  sep("the same function written as a chain, for comparison");
  const q = withThen();
  console.log("after calling g");
  console.log("  resolved:", await q);

  sep("an async function always returns a promise, even for a plain value");
  console.log("plain() instanceof Promise", plain() instanceof Promise);
  console.log("  and it resolves to", await plain());

  sep("and a throw becomes a rejection, which is the whole error story");
  console.log("  caught:", await failing().catch((err) => err.message));

  sep("a try/catch around an await catches a rejection like any other error");
  console.log("  ", await guarded());

  sep("but a rejection nobody awaits has no caller to catch it");
  failing();                       // no await, no catch, no handler
  console.log("(the rejection above is reported after this line)");
})();
