#include <cstdio>
#include <stdexcept>

// A C-style resource with explicit acquire and release, in the shape a real C
// library has: a constructor function and a matching destroy function.
struct Handle {
    int id;
};

static int next_id = 1;

Handle *handle_open(void) {
    Handle *handle = new Handle{next_id};
    next_id += 1;
    std::printf("opened handle %d\n", handle->id);
    return handle;
}

void handle_close(Handle *handle) {
    if (handle != nullptr) {
        std::printf("closed handle %d\n", handle->id);
        delete handle;
    }
}

// The wrapper. The release lives in the destructor, so it happens on every path
// out of the scope -- including the path that leaves by throwing.
class HandleOwner {
public:
    HandleOwner() : handle_(handle_open()) {}
    ~HandleOwner() { handle_close(handle_); }

    HandleOwner(const HandleOwner &) = delete;
    HandleOwner &operator=(const HandleOwner &) = delete;

    int id() const { return handle_->id; }

private:
    Handle *handle_;
};

void use_then_maybe_throw(bool should_throw) {
    HandleOwner owner;
    std::printf("using handle %d\n", owner.id());
    if (should_throw) {
        throw std::runtime_error("something went wrong");
    }
    std::printf("finished with handle %d\n", owner.id());
}

int main() {
    try {
        use_then_maybe_throw(true);
    } catch (const std::runtime_error &error) {
        std::printf("caught: %s\n", error.what());
    }

    use_then_maybe_throw(false);
    return 0;
}
