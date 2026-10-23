# Fixtures — every block here must FAIL, and fail for the stated reason

`EXPECTED_BAD_FAILURES` in `tools/verify_examples.py` is the count. If this file
ever fails *fewer* times, the harness has stopped catching something and the
self-test fails on purpose. Five blocks, five distinct reasons.

## 1. a `js run` whose transcript is wrong

```js run
const parts = ["a", "b"];
console.log(parts.join("-"));
```

```text
a+b
```

## 2. a `ts run` whose transcript is wrong

```ts run
const n: number = 2;
console.log(`n squared = ${n * n}`);
```

```text
n squared = 5
```

## 3. a `bad` block that is not actually wrong

`tsc` accepts this, so the claim "this does not compile" is false.

```ts bad
const greeting: string = "hello";
console.log(greeting);
```

```text
error TS2322
```

## 4. a `js run` that dies at runtime

```js run
const config = null;
console.log(config.timeout);
```

## 5. a `js run` that writes to stderr

A `run` block must keep stderr empty, because a diagnostic that leaks into the
transcript is a claim the chapter did not make.

```js run
console.error("something is wrong");
console.log("still printed");
```

```text
still printed
```
