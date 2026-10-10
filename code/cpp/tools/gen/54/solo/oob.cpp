#include <cstddef>
#include <cstdio>
#include <vector>

// A vector's operator[] does not check its index. It is a pointer addition with
// a friendlier face, and it is the fastest way to read or write memory the
// allocator did not give you. The sanitizer is what turns that into a message
// instead of a mystery.
int main() {
    std::vector<int> slots(4, 0);
    const std::size_t index = 7;  // slots.size() is 4

    std::printf("writing slot %zu of %zu\n", index, slots.size());
    slots[index] = 1;  // heap-buffer-overflow, caught here
    std::printf("this line is never reached\n");
    return 0;
}
