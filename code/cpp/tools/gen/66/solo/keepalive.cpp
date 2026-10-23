// What a connection costs, counted.
//
// A server's work per request divides into two parts: the calls it makes once per
// connection, and the calls it makes once per request. Only the first one changes
// when clients keep their connections open, and the table is the arithmetic of
// that change.
//
// The counts are of calls, not of syscalls: this is a model of what a server
// does, and the model is exact. Whether each call is one syscall or none is a
// property of your standard library, not of the shape of the problem.
#include <cstddef>
#include <cstdio>

namespace {
constexpr long long REQUESTS = 10000;
constexpr long long SETUP_CALLS = 3;    // accept, and the options set on it
constexpr long long TEARDOWN_CALLS = 1; // close
constexpr long long REQUEST_CALLS = 2;  // read the request, write the response

struct Result {
    long long connections = 0;
    long long setup = 0;
    long long per_request = 0;
    long long total = 0;
};

// requests_per_connection == 0 means one connection for the whole run.
Result run(long long requests_per_connection) {
    Result r;
    if (requests_per_connection == 0) {
        r.connections = 1;
    } else {
        r.connections = (REQUESTS + requests_per_connection - 1) /
                        requests_per_connection;
    }
    r.setup = r.connections * (SETUP_CALLS + TEARDOWN_CALLS);
    r.per_request = REQUESTS * REQUEST_CALLS;
    r.total = r.setup + r.per_request;
    return r;
}
}  // namespace

int main() {
    const long long settings[] = {1, 5, 20, 100, 0};

    std::printf("%lld requests, %lld calls to set up and tear down a connection, "
                "%lld per request\n\n", REQUESTS, SETUP_CALLS + TEARDOWN_CALLS,
                REQUEST_CALLS);
    std::printf("%9s %12s %10s %14s %10s %10s\n", "req/conn", "connections",
                "setup", "per request", "total", "per request");

    Result one_each;
    Result one_connection;
    for (long long setting : settings) {
        const Result r = run(setting);
        if (setting == 1) one_each = r;
        if (setting == 0) one_connection = r;
        if (setting == 0) {
            std::printf("%9s %12lld %10lld %14lld %10lld %10.2f\n", "all",
                        r.connections, r.setup, r.per_request, r.total,
                        static_cast<double>(r.total) /
                            static_cast<double>(REQUESTS));
        } else {
            std::printf("%9lld %12lld %10lld %14lld %10lld %10.2f\n", setting,
                        r.connections, r.setup, r.per_request, r.total,
                        static_cast<double>(r.total) /
                            static_cast<double>(REQUESTS));
        }
    }

    std::printf("\nthe per-request calls are the same in every row: %s\n",
                one_each.per_request == one_connection.per_request ? "yes" : "no");
    std::printf("the setup calls fall from %lld to %lld, a factor of %lld\n",
                one_each.setup, one_connection.setup,
                one_each.setup / one_connection.setup);
    std::printf("the total falls from %lld to %lld, a factor of %.1f\n",
                one_each.total, one_connection.total,
                static_cast<double>(one_each.total) /
                    static_cast<double>(one_connection.total));
    std::printf("so the setup cost is %lld of the %lld calls one-per-request makes\n",
                one_each.setup, one_each.total);
    std::printf("keeping connections open removes most of the connection cost: %s\n",
                one_connection.setup * 100 < one_each.setup ? "yes" : "no");
    std::printf("it does not remove the per-request cost: %s\n",
                one_connection.per_request == one_each.per_request ? "yes" : "no");
}
