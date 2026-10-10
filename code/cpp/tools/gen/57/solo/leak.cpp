#include <cstdio>
#include <stdexcept>

// The same resource as the previous exercise, opened and closed by hand. Nothing
// here is wrong until the throw arrives, and then the release is simply a
// statement that never runs.
struct Handle {
    int id;
};

static int opened = 0;
static int closed = 0;

Handle *handle_open(void) {
    Handle *handle = new Handle{opened};
    opened += 1;
    return handle;
}

void handle_close(Handle *handle) {
    closed += 1;
    delete handle;
}

void use_raw(bool should_throw) {
    Handle *handle = handle_open();
    if (should_throw) {
        delete handle;  // comment this line out to see the leak
        throw std::runtime_error("something went wrong");
    }
    handle_close(handle);
}

int main() {
    try {
        use_raw(true);
    } catch (const std::runtime_error &error) {
        std::printf("caught: %s\n", error.what());
    }

    use_raw(false);

    std::printf("opened %d, closed %d\n", opened, closed);
    std::printf("handles still open: %d\n", opened - closed);
    return 0;
}
