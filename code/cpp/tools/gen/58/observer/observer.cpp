#include <cstdio>
#include <functional>
#include <utility>
#include <vector>

// The smallest useful observer: a list of callbacks with handles, so a
// subscriber can detach itself. A handle is returned rather than the subscriber
// being removed by pointer, because a copy of a callback is not the same
// callback and comparing them is not something std::function supports.
template <typename... Args>
class Signal {
public:
    using Slot = std::function<void(Args...)>;

    int connect(Slot slot) {
        const int id = next_id_;
        next_id_ += 1;
        slots_.push_back({id, std::move(slot)});
        return id;
    }

    void disconnect(int id) {
        for (auto it = slots_.begin(); it != slots_.end(); ++it) {
            if (it->first == id) {
                slots_.erase(it);
                return;
            }
        }
    }

    // Iterating a copy is deliberate: a slot that disconnects itself while the
    // signal is being emitted would otherwise invalidate the iterator.
    void emit(Args... args) const {
        const std::vector<std::pair<int, Slot>> copy = slots_;
        for (const auto &entry : copy) {
            entry.second(args...);
        }
    }

    std::size_t count() const { return slots_.size(); }

private:
    std::vector<std::pair<int, Slot>> slots_;
    int next_id_ = 1;
};

class Button {
public:
    Signal<int> &clicked() { return clicked_; }

    void click() {
        presses_ += 1;
        clicked_.emit(presses_);
    }

private:
    Signal<int> clicked_;
    int presses_ = 0;
};

// A subscriber that owns its subscription. The destructor is what makes the
// lifetime correct, which is the same idea as the handle wrapper in Chapter 57.
class Logger {
public:
    explicit Logger(Signal<int> &signal) : signal_(signal) {
        handle_ = signal_.connect([](int press) {
            std::printf("  logger saw press %d\n", press);
        });
    }

    ~Logger() {
        std::printf("  logger detaching\n");
        signal_.disconnect(handle_);
    }

    Logger(const Logger &) = delete;
    Logger &operator=(const Logger &) = delete;

private:
    Signal<int> &signal_;
    int handle_ = 0;
};

int main() {
    Button button;
    button.clicked().connect([](int press) {
        std::printf("  counter saw press %d\n", press);
    });

    std::printf("subscribers: %zu\n", button.clicked().count());
    button.click();

    {
        Logger logger{button.clicked()};
        std::printf("subscribers: %zu\n", button.clicked().count());
        button.click();
    }

    std::printf("subscribers: %zu\n", button.clicked().count());
    button.click();
    return 0;
}
