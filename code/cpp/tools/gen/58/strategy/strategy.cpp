#include <cstdio>

// A policy is just a small value with a member function. It has no base class,
// no virtual function and no pointer to itself.
struct FlatRate {
    int cost(int grams) const {
        (void)grams;
        return 200;
    }
};

struct ByWeight {
    int cost(int grams) const { return grams * 3; }
};

// The policy is a template parameter, so the compiler knows which one this is
// and can call it directly. There is no indirection at all -- and the price is
// that `Order<FlatRate>` and `Order<ByWeight>` are two different types.
template <typename Policy>
class Order {
public:
    explicit Order(Policy policy) : policy_(policy) {}

    void add(int grams) { grams_ += grams; }

    int shipping() const { return policy_.cost(grams_); }

private:
    Policy policy_;
    int grams_ = 0;
};

// The same idea chosen at run time instead of compile time. One type, one
// indirection, and the ability to change the policy after construction.
class RuntimeOrder {
public:
    struct Policy {
        virtual ~Policy() = default;
        virtual int cost(int grams) const = 0;
    };

    explicit RuntimeOrder(const Policy &policy) : policy_(&policy) {}

    void add(int grams) { grams_ += grams; }

    int shipping() const { return policy_->cost(grams_); }

private:
    const Policy *policy_;
    int grams_ = 0;
};

struct RuntimeFlat : RuntimeOrder::Policy {
    int cost(int grams) const override {
        (void)grams;
        return 200;
    }
};

struct RuntimeWeight : RuntimeOrder::Policy {
    int cost(int grams) const override { return grams * 3; }
};

int main() {
    Order<FlatRate> flat{FlatRate{}};
    Order<ByWeight> weight{ByWeight{}};
    flat.add(400);
    weight.add(400);

    std::printf("compile-time policy, flat   = %d\n", flat.shipping());
    std::printf("compile-time policy, weight = %d\n", weight.shipping());

    const RuntimeFlat runtime_flat;
    const RuntimeWeight runtime_weight;
    RuntimeOrder dynamic_flat{runtime_flat};
    RuntimeOrder dynamic_weight{runtime_weight};
    dynamic_flat.add(400);
    dynamic_weight.add(400);

    std::printf("run-time policy, flat       = %d\n", dynamic_flat.shipping());
    std::printf("run-time policy, weight     = %d\n", dynamic_weight.shipping());
    return 0;
}
