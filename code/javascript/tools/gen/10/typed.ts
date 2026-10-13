// The three class features TypeScript adds: `abstract`, `protected`, and
// parameter properties.  All three disappear at runtime.
abstract class Account {
  protected readonly history: number[] = [];
  #id: string;

  constructor(id: string) {
    this.#id = id;
  }

  get id(): string {
    return this.#id;
  }

  deposit(amount: number): void {
    this.history.push(amount);
  }

  // An abstract method has no body; every subclass must supply one.
  abstract balance(): number;
}

class Current extends Account {
  private overdraft: number;

  constructor(id: string, overdraft = 0) {
    super(id);
    this.overdraft = overdraft;
  }

  balance(): number {
    return this.history.reduce((acc, n) => acc + n, 0) + this.overdraft;
  }
}

class Savings extends Account {
  constructor(id: string, private rate: number) {
    super(id);
  }

  balance(): number {
    const sum = this.history.reduce((acc, n) => acc + n, 0);
    return sum * (1 + this.rate);
  }
}

const accounts: Account[] = [new Current("C1", 100), new Savings("S1", 0.05)];
for (const a of accounts) {
  a.deposit(200);
  console.log(a.id, a.balance());
}

// The union is checked exhaustively, so a new subclass would be a compile
// error here rather than a silent `undefined`.
type Kind = Current | Savings;
function label(k: Kind): string {
  return k instanceof Savings ? "savings" : "current";
}
console.log(accounts.map((a) => label(a as Kind)).join(" "));

// `Account` cannot be constructed, which the checker enforces.
const made: Account = new Current("C2");
console.log("made", made.id, made.balance());
