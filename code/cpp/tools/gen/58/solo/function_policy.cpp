#include <cstdio>
#include <functional>
#include <utility>

// A third way to express a policy: erase the type instead of naming it or
// inheriting from it. One Order type holds any callable, at the price of an
// indirect call -- the same price the virtual version pays.
class Order {
public:
    using Policy = std::function<int(int)>;

    explicit Order(Policy policy) : policy_(std::move(policy)) {}

    void add(int grams) { grams_ += grams; }

    void set_policy(Policy policy) { policy_ = std::move(policy); }

    int shipping() const { return policy_(grams_); }

private:
    Policy policy_;
    int grams_ = 0;
};

int main() {
    Order flat{[](int grams) {
        (void)grams;
        return 200;
    }};
    Order weight{[](int grams) { return grams * 3; }};

    flat.add(400);
    weight.add(400);

    std::printf("std::function, flat   = %d\n", flat.shipping());
    std::printf("std::function, weight = %d\n", weight.shipping());

    // The advantage this has over the template version: the policy can be
    // replaced after construction, because the type did not change.
    Order changeable{[](int grams) { return grams; }};
    changeable.add(400);
    std::printf("before the swap       = %d\n", changeable.shipping());

    changeable.set_policy([](int grams) { return grams / 2; });
    std::printf("after the swap        = %d\n", changeable.shipping());
    return 0;
}
