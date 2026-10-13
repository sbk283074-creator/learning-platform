// The error-first callback: one convention, and the reason it exists.
// Everything here is synchronous, so the transcript reads in order.
const sep = (t) => console.log("\n-- " + t);

const store = { ada: { id: 1, name: "Ada" } };

function findUser(name, cb) {
  if (typeof name !== "string") {
    cb(new TypeError("name must be a string"));
    return;
  }
  const user = store[name];
  if (!user) {
    cb(new Error(`no user named ${name}`));
    return;
  }
  cb(null, user);
}

sep("success passes null as the first argument");
findUser("ada", (err, user) => {
  if (err) {
    console.log("error path", err.message);
    return;
  }
  console.log("success    ", user.name);
});

sep("and failure passes the error, with no second argument");
findUser("bob", (err, user) => {
  console.log("err.message", err.message);
  console.log("user       ", String(user));
});
findUser(42, (err) => console.log("err.name   ", err.constructor.name));

sep("the convention is the whole protocol -- nothing enforces it");
function sloppy(name, cb) {
  cb(store[name]);            // no error slot at all
}
sloppy("nobody", (first) => console.log("first arg is", String(first), "(an error would be here)"));

sep("a synchronous callback is just a call, so its throw reaches the caller");
try {
  findUser("ada", () => {
    throw new Error("from inside the callback");
  });
} catch (err) {
  console.log("caught by the caller", err.message);
}

sep("and the callback runs before the next line, so nesting is the only order");
const order = [];
function step(label, next) {
  order.push(label);
  next();
}
step("first", () => step("second", () => step("third", () => {})));
console.log("order      ", JSON.stringify(order));

sep("the nesting is what becomes unreadable, not the callbacks themselves");
function readConfig(name, cb) {
  cb(null, { name, retries: 3 });
}
function connect(cfg, cb) {
  cb(null, `connected to ${cfg.name} with ${cfg.retries} retries`);
}
readConfig("db", (err, cfg) => {
  if (err) return;
  connect(cfg, (err2, message) => {
    if (err2) return;
    console.log("two levels deep:", message);
  });
});
console.log("(the nested callback above already ran, because these are synchronous)");
