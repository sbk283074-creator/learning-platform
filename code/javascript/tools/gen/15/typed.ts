// Typed async: the return type is a Promise, `Awaited<T>` names what an
// await produces, and the combinators keep the element types.
async function delay<T>(value: T): Promise<T> {
  await null;
  return value;
}

async function main(): Promise<void> {
  const n = await delay(21);
  console.log("awaited", n * 2);

  // Promise.all over a tuple keeps the tuple, so nothing widens to any.
  const [a, b, c] = await Promise.all([delay(1), delay("two"), delay(true)]);
  console.log("all", typeof a, typeof b, typeof c);

  // Awaited<T> is the type an await would give you, which is handy in a
  // signature that passes the promise through.
  type Resolved = Awaited<Promise<number>>;
  const r: Resolved = await delay(3);
  console.log("resolved", r);

  // allSettled never rejects, so each result is a union the checker makes
  // you narrow before you can read the value.
  const settled = await Promise.allSettled([
    delay(1),
    Promise.reject(new Error("nope")),
  ]);
  for (const s of settled) {
    if (s.status === "fulfilled") {
      console.log("fulfilled", s.value);
    } else {
      console.log("rejected", s.reason instanceof Error ? s.reason.message : s.reason);
    }
  }

  // An async function is a Promise<void>, and the checker enforces that a
  // non-void return has to be dealt with.
  const sideEffect: () => Promise<void> = async () => {
    console.log("side effect ran");
  };
  await sideEffect();
}

void main();
