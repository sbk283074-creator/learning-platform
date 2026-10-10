#include <cstddef>
#include <cstdio>

// The order a protocol documents its fields in, which is the order a reader
// writes them in.
struct Packet {
    char kind;
    double timestamp;
    short length;
};

// The same three fields, ordered by decreasing alignment. A wire format does
// not care about the in-memory layout; a struct does.
struct OrderedPacket {
    double timestamp;
    short length;
    char kind;
};

static_assert(sizeof(Packet) == 24, "LP64");
static_assert(sizeof(OrderedPacket) == 16, "LP64");

int main() {
    std::printf("Packet        sizeof=%zu align=%zu\n", sizeof(Packet), alignof(Packet));
    std::printf("  kind        offset=%zu\n", offsetof(Packet, kind));
    std::printf("  timestamp   offset=%zu\n", offsetof(Packet, timestamp));
    std::printf("  length      offset=%zu\n", offsetof(Packet, length));

    std::printf("OrderedPacket sizeof=%zu align=%zu\n",
                sizeof(OrderedPacket), alignof(OrderedPacket));
    std::printf("  timestamp   offset=%zu\n", offsetof(OrderedPacket, timestamp));
    std::printf("  length      offset=%zu\n", offsetof(OrderedPacket, length));
    std::printf("  kind        offset=%zu\n", offsetof(OrderedPacket, kind));

    const std::size_t members = sizeof(char) + sizeof(double) + sizeof(short);
    std::printf("members alone = %zu bytes, Packet carries %zu\n",
                members, sizeof(Packet));
    std::printf("reordering saves %zu bytes per packet\n",
                sizeof(Packet) - sizeof(OrderedPacket));
    return 0;
}
