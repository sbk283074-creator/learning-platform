// A method is a function that needs a receiver.  Detach it and the
// receiver is gone -- three ways to keep it.
const sep = (t) => console.log("\n-- " + t);

class Cart {
  items = [];
  constructor(owner) {
    this.owner = owner;
  }
  add(item) {
    this.items.push(item);
    return this.items.length;
  }
}

const cart = new Cart("Ada");

sep("called as a method, `this` is the object");
console.log("cart.add('apple')     ", cart.add("apple"));

sep("detached and called, `this` is undefined and it throws");
const detached = cart.add;
try {
  detached("pear");
} catch (err) {
  console.log("detached('pear')      ", `${err.constructor.name}: ${err.message}`);
}

sep("a callback is a detached call, even though it does not look like one");
try {
  ["pear"].forEach(cart.add);
} catch (err) {
  console.log("forEach(cart.add)     ", `${err.constructor.name}: ${err.message}`);
}

sep("fix 1: bind, which produces a new function with the receiver baked in");
const bound = cart.add.bind(cart);
console.log("bound('plum')         ", bound("plum"));
console.log("items                 ", JSON.stringify(cart.items));

sep("fix 2: an arrow property, which captures the receiver once");
class Cart2 {
  items = [];
  add = (item) => {
    this.items.push(item);
    return this.items.length;
  };
}
const c2 = new Cart2();
const detached2 = c2.add;
console.log("detached2('fig')      ", detached2("fig"));
console.log("items                 ", JSON.stringify(c2.items));
console.log("own, not on prototype ", Object.hasOwn(c2, "add"));

sep("fix 3: a wrapper, which keeps the call a method call");
console.log("[1, 2].map((n) => cart.add('x' + n))", JSON.stringify([1, 2].map((n) => cart.add("x" + n))));
console.log("items                 ", JSON.stringify(cart.items));
