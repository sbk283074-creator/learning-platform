// A generator function returns an iterator, and the body runs lazily.
const sep = (t) => console.log("\n-- " + t);

function* three() {
  console.log("  body started");
  yield 1;
  console.log("  between 1 and 2");
  yield 2;
  return "done";
}

sep("nothing in the body runs until the first next()");
const it = three();
console.log("created the iterator");
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()));
console.log("next()  ", JSON.stringify(it.next()), "(stays done)");

sep("the returned value is not yielded, so for..of never sees it");
function* withReturn() {
  yield 1;
  yield 2;
  return "ignored by for..of";
}
console.log("for..of    ", JSON.stringify([...withReturn()]));
const manual = withReturn();
manual.next();
manual.next();
console.log("manual     ", JSON.stringify(manual.next()));

sep("a generator object is both an iterator and an iterable");
function* g() {
  yield "x";
}
const obj = g();
console.log("obj[Symbol.iterator]() === obj", obj[Symbol.iterator]() === obj);
console.log("so it can be spread           ", JSON.stringify([...obj]));

sep("yield is an expression, so the caller can send a value back in");
function* adder() {
  const a = yield "give me a";
  const b = yield "give me b";
  return a + b;
}
const conv = adder();
console.log("next()      ", JSON.stringify(conv.next()));
console.log("next(10)    ", JSON.stringify(conv.next(10)));
console.log("next(32)    ", JSON.stringify(conv.next(32)));

sep("the first next() argument is discarded -- there is nothing to receive it");
const conv2 = adder();
console.log("next(999)   ", JSON.stringify(conv2.next(999)));

sep("a yield inside a loop is one suspension point, used many times");
function* counted(limit) {
  for (let i = 1; i <= limit; i++) {
    yield i * i;
  }
}
console.log("counted(4)  ", JSON.stringify([...counted(4)]));

sep("and a generator can be closed early, which is what break does");
function* noisy() {
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    console.log("  finally ran");
  }
}
for (const v of noisy()) {
  console.log("saw", v);
  if (v === 2) break;
}
