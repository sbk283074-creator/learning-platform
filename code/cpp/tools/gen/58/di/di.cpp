#include <cstdio>
#include <string>
#include <vector>

// The seam is an interface with no data and no implementation. It exists so that
// the code under test can be given a stand-in, not so that the program can have
// a taxonomy of classes.
struct Clock {
    virtual ~Clock() = default;
    virtual long long now_millis() const = 0;
};

struct SessionStore {
    virtual ~SessionStore() = default;
    virtual void save(const std::string &token, long long expires_at) = 0;
    virtual std::size_t count() const = 0;
};

// The class under test. It takes what it needs as constructor arguments, so
// there is nothing to configure, no singleton to reset, and no framework
// involved: dependency injection is just a parameter list.
class Login {
public:
    Login(const Clock &clock, SessionStore &store) : clock_(clock), store_(store) {}

    std::string log_in(const std::string &user) {
        const std::string token = "token-for-" + user;
        store_.save(token, clock_.now_millis() + lifetime_ms);
        return token;
    }

private:
    static constexpr long long lifetime_ms = 3600000;

    const Clock &clock_;
    SessionStore &store_;
};

// The real implementations.
struct SystemClock : Clock {
    long long now_millis() const override { return 1000; }
};

struct MemoryStore : SessionStore {
    void save(const std::string &token, long long expires_at) override {
        entries.push_back({token, expires_at});
    }

    std::size_t count() const override { return entries.size(); }

    std::vector<std::pair<std::string, long long>> entries;
};

// The test double. A fixed clock makes the expiry a number the test can assert
// instead of a range it has to guess at.
struct FixedClock : Clock {
    long long fixed = 0;
    long long now_millis() const override { return fixed; }
};

int main() {
    FixedClock clock;
    clock.fixed = 500;
    MemoryStore store;
    Login login{clock, store};

    const std::string token = login.log_in("lucas");
    std::printf("token   = %s\n", token.c_str());
    std::printf("stored  = %zu\n", store.count());
    std::printf("expires = %lld\n", store.entries[0].second);
    return 0;
}
