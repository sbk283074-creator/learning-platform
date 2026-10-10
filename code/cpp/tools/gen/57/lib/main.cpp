#include <cstddef>
#include <cstdio>

#include "stack.h"

// A C handle needs an owner. In C that is a comment and a convention; in C++ it
// is a destructor, and the compiler enforces it -- there is no path out of this
// function that skips the free.
class StackOwner {
public:
    StackOwner() : handle_(stack_new()) {}

    ~StackOwner() {
        std::printf("freeing the handle\n");
        stack_free(handle_);
    }

    // Owning a resource means refusing to copy it. Two owners of one handle
    // would each free it, and the second free is the bug.
    StackOwner(const StackOwner &) = delete;
    StackOwner &operator=(const StackOwner &) = delete;

    void push(int value) { stack_push(handle_, value); }

    bool pop(int &out) { return stack_pop(handle_, &out) == 0; }

    std::size_t size() const { return stack_size(handle_); }

private:
    Stack *handle_;
};

int main() {
    StackOwner stack;

    for (int i = 1; i <= 4; ++i) {
        stack.push(i * i);
    }
    std::printf("size after four pushes = %zu\n", stack.size());

    int value = 0;
    while (stack.pop(value)) {
        std::printf("popped %d\n", value);
    }
    std::printf("size after draining    = %zu\n", stack.size());

    if (!stack.pop(value)) {
        std::printf("popping an empty stack failed, as it should\n");
    }
    return 0;
}
