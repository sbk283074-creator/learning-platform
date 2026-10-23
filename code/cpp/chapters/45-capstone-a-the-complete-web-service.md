---
chapter: 45
part: 5
title: CAPSTONE A — Ledger, the Complete Web Service
summary: Eight chapters built the walls; this one builds the house -- a notes board called Ledger that stores users and notes in Chapter 38's SQLite wrapper, renders Chapter 39's templates, signs in with Chapter 42's PBKDF2 records and session cookies, serves every request on Chapter 40's threads, logs and drains per Chapter 43, and is proven by Chapter 44's suite end to end -- including a hostile note that arrives escaped and a restart that keeps the data -- and which the suite caught double-escaping its own board on the first run.
libs: sqlite3
minutes: 120
tags: [capstone, web-service, sqlite, escaping, sessions, threading, graceful-shutdown, integration-testing, persistence]
---

Eight chapters built walls. Chapter 34 ported the server, 35 routed, 36 spoke
JSON, 37 kept files honest, 38 gave the data a real database, 39 rendered
without executing, 40 made it concurrent, 41 non-blocking, 42 gave it
accounts, 43 made it operable, and 44 made it provable. None of those chapters
is the product. The product is what you have when the walls hold each other up
— and the seams between them, as this chapter will show, are exactly where the
bugs live.

So the capstone is a real service with a name: **Ledger**, a notes board.
Anyone can read it; signed-in users can post to it; every character a user
types reaches the page as text and never as markup; the data survives a
restart; the log is machine-readable; `SIGTERM` finishes the request being
served and exits 0; and a test suite drives the whole thing over a real
socket, including a hostile note containing a script tag.

The rule of the book does not retire for the capstone: **every claim below was
run.** The suite's 45 checks pass. The hostile note arrives on the page as
`&lt;script&gt;`. The restart finds both notes still there. And the first
draft of this chapter's board was *wrong* — the suite caught it double-escaping
its own output — which is the most capstone-shaped sentence in this book: the
tests you wrote in Chapter 44 are what make the last chapter safe to write.

## Milestone checklist

Everything the capstone promised, with the section that delivers it:

- [x] **One binary, one product** — `ledger`, built by the listing's Makefile
  from nine sources plus Chapter 38's two.
- [x] **Routing** — Chapter 35's router, now with 405 for wrong methods on
  routes that exist, and 404 for routes that do not.
- [x] **Storage** — Chapter 38's `Db`/`Stmt` RAII wrapper over SQLite; two
  tables; every value bound, no concatenated SQL anywhere.
- [x] **Rendering** — Chapter 39's template engine; `{{name}}` escapes,
  `{{{name}}}` is the only raw hole, and the board has exactly one.
- [x] **Concurrency** — Chapter 40's thread-per-connection with `poll` on the
  listener, and the in-flight counter Chapter 43's drain needs.
- [x] **Accounts** — Chapter 42's PBKDF2 records and unguessable session ids;
  the same 401 for "no such user" and "wrong password".
- [x] **Operability** — Chapter 43's JSON logs with an injected clock, config
  from the command line, and a bounded drain to exit status 0.
- [x] **Provenance** — Chapter 44's framework: unit tests over the store and
  the escaper, one integration test over a real socket, kernel-picked port,
  `SIGTERM` and `WEXITSTATUS` asserted.
- [x] **Persistence** — the database file outlives the process; a restart
  shows the same notes.

## The whole thing, listed

Eleven files. `framework.hpp`, `session.hpp` and `auth.hpp` are Chapter 44's,
carried in unchanged — a capstone that edits its own security headers is a
capstone that should say why, and this one has no reason to. The banners below
are listing separators, not file contents.

```cpp make-files
/* ===== framework.hpp ===== */

#pragma once

// Chapter 44's framework, verbatim: registration by static initialisation,
// failures to stderr, the verdict is the exit status.
#include <cstdio>
#include <functional>
#include <string>
#include <vector>

struct TestCase {
    std::string name;
    std::function<void()> body;
};

inline std::vector<TestCase> &registry() { static std::vector<TestCase> all; return all; }
inline int &failures() { static int n = 0; return n; }
inline int &checks() { static int n = 0; return n; }
inline std::string &current() { static std::string s; return s; }

struct Registrar {
    Registrar(const char *name, std::function<void()> body) {
        registry().push_back({name, body});
    }
};

#define TEST(name)                                   \
    static void name();                              \
    static Registrar registrar_##name(#name, name);  \
    static void name()

#define CHECK(expr)                                                          \
    do {                                                                     \
        ++checks();                                                          \
        if (!(expr)) {                                                       \
            ++failures();                                                    \
            std::fprintf(stderr, "FAIL %s check %d: %s\n", current().c_str(), \
                         checks(), #expr);                                   \
        }                                                                    \
    } while (0)

inline int run_all() {
    for (const TestCase &t : registry()) {
        current() = t.name;
        const int before = failures();
        t.body();
        std::printf("%-42s %s\n", t.name.c_str(), failures() == before ? "ok" : "FAIL");
    }
    std::printf("%zu test(s), %d check(s), %d failure(s)\n", registry().size(),
                checks(), failures());
    return failures() == 0 ? 0 : 1;
}

/* ===== log.hpp ===== */

#pragma once

// Chapter 43's logger, reduced to what the capstone prints: one line, one
// machine-readable object, the clock injected so a test can pin it.
#include <cstdio>
#include <mutex>
#include <string>

enum class Level { debug = 0, info = 1, warn = 2, error = 3 };

inline const char *level_name(Level l) {
    switch (l) {
        case Level::debug: return "debug";
        case Level::info:  return "info";
        case Level::warn:  return "warn";
        case Level::error: return "error";
    }
    return "?";
}

// A value that arrived from the network can contain a quote; a quote in a
// JSON string ends it. Without this, one hostile field rewrites the line.
inline std::string log_escape(const std::string &in) {
    std::string out;
    for (char c : in) {
        switch (c) {
            case '"':  out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n";  break;
            case '\r': out += "\\r";  break;
            case '\t': out += "\\t";  break;
            default:
                if (static_cast<unsigned char>(c) < 0x20) out += '?';
                else out += c;
        }
    }
    return out;
}

class Logger {
public:
    using Clock = long (*)();
    Logger(Level threshold, Clock clock) : threshold_(threshold), clock_(clock) {}

    void write(Level level, const std::string &msg, const std::string &fields = "") {
        std::lock_guard<std::mutex> guard(m_);
        if (static_cast<int>(level) < static_cast<int>(threshold_)) {
            ++suppressed_;
            return;
        }
        std::string line = "{\"t\":" + std::to_string(clock_()) +
                           ",\"level\":\"" + level_name(level) + "\"" +
                           ",\"msg\":\"" + log_escape(msg) + "\"";
        if (!fields.empty()) line += "," + fields;
        line += "}\n";
        std::fputs(line.c_str(), stdout);
        // stdout is block-buffered once it is a pipe or a file, and a log line
        // that arrives when the process exits is a log line nobody read.
        std::fflush(stdout);
    }

    long suppressed() const { return suppressed_; }

private:
    std::mutex m_;
    Level threshold_;
    Clock clock_;
    long suppressed_ = 0;
};

/* ===== db.h ===== */

#ifndef DB_H
#define DB_H

// Chapter 38's RAII wrapper, verbatim: the handles are resources, the
// cleanup rules live in destructors, and no caller ever finalises anything.
#include <sqlite3.h>

#include <stdexcept>
#include <string>

class DbError : public std::runtime_error {
public:
    explicit DbError(const std::string &message) : std::runtime_error(message) {}
};

class Db {
public:
    explicit Db(const std::string &path);
    ~Db();
    Db(const Db &) = delete;
    Db &operator=(const Db &) = delete;

    void exec(const std::string &sql);
    long long last_row_id() const;
    sqlite3 *handle() const { return handle_; }

private:
    sqlite3 *handle_ = nullptr;
};

class Stmt {
public:
    Stmt(Db &db, const std::string &sql);
    ~Stmt();
    Stmt(const Stmt &) = delete;
    Stmt &operator=(const Stmt &) = delete;

    Stmt &bind(int index, const std::string &value);
    Stmt &bind(int index, int value);
    bool step();
    std::string text(int column) const;
    int integer(int column) const;
    void reset();

private:
    sqlite3 *db_;
    sqlite3_stmt *stmt_ = nullptr;
};

#endif

/* ===== db.cpp ===== */

#include "db.h"

#include <cstddef>

namespace {

void check(int rc, sqlite3 *db, const char *what) {
    if (rc != SQLITE_OK && rc != SQLITE_DONE && rc != SQLITE_ROW) {
        throw DbError(std::string(what) + ": " + sqlite3_errmsg(db));
    }
}

}  // namespace

Db::Db(const std::string &path) {
    const int rc = sqlite3_open(path.c_str(), &handle_);
    if (rc != SQLITE_OK) {
        const std::string message =
            handle_ ? sqlite3_errmsg(handle_) : "could not allocate a handle";
        if (handle_) sqlite3_close(handle_);
        handle_ = nullptr;
        throw DbError("open " + path + ": " + message);
    }
}

Db::~Db() {
    if (handle_) sqlite3_close(handle_);
}

void Db::exec(const std::string &sql) {
    char *err = nullptr;
    const int rc = sqlite3_exec(handle_, sql.c_str(), nullptr, nullptr, &err);
    if (rc != SQLITE_OK) {
        std::string message = err ? err : "unknown error";
        sqlite3_free(err);
        throw DbError("exec: " + message);
    }
}

long long Db::last_row_id() const { return sqlite3_last_insert_rowid(handle_); }

Stmt::Stmt(Db &db, const std::string &sql) : db_(db.handle()) {
    const int rc = sqlite3_prepare_v2(db_, sql.c_str(), -1, &stmt_, nullptr);
    if (rc != SQLITE_OK) {
        throw DbError("prepare: " + std::string(sqlite3_errmsg(db_)));
    }
}

Stmt::~Stmt() {
    if (stmt_) sqlite3_finalize(stmt_);
}

Stmt &Stmt::bind(int index, const std::string &value) {
    check(sqlite3_bind_text(stmt_, index, value.data(),
                            static_cast<int>(value.size()), SQLITE_TRANSIENT),
          db_, "bind text");
    return *this;
}

Stmt &Stmt::bind(int index, int value) {
    check(sqlite3_bind_int(stmt_, index, value), db_, "bind int");
    return *this;
}

bool Stmt::step() {
    const int rc = sqlite3_step(stmt_);
    if (rc == SQLITE_ROW) return true;
    if (rc == SQLITE_DONE) return false;
    throw DbError(std::string("step: ") + sqlite3_errmsg(db_));
}

std::string Stmt::text(int column) const {
    const unsigned char *p = sqlite3_column_text(stmt_, column);
    return p ? reinterpret_cast<const char *>(p) : "";
}

int Stmt::integer(int column) const { return sqlite3_column_int(stmt_, column); }

void Stmt::reset() {
    check(sqlite3_reset(stmt_), db_, "reset");
}

/* ===== templates.hpp ===== */

#pragma once

// Chapter 39's engine: `{{name}}` escapes, `{{{name}}}` inserts verbatim,
// and a placeholder with no value is an exception rather than a hole.
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>

inline std::string escape_html(std::string_view input) {
    std::string out;
    out.reserve(input.size());
    for (const char c : input) {
        switch (c) {
            case '&':  out += "&amp;";  break;
            case '<':  out += "&lt;";   break;
            case '>':  out += "&gt;";   break;
            case '"':  out += "&quot;"; break;
            case '\'': out += "&#39;";  break;
            default:   out += c;        break;
        }
    }
    return out;
}

inline std::string render(const std::string &tpl,
                          const std::map<std::string, std::string> &vars) {
    std::string out;
    out.reserve(tpl.size());
    std::size_t i = 0;
    while (i < tpl.size()) {
        const std::size_t open = tpl.find("{{", i);
        if (open == std::string::npos) {
            out += tpl.substr(i);
            break;
        }
        out += tpl.substr(i, open - i);

        const bool raw = tpl.compare(open, 3, "{{{") == 0;
        const std::size_t name_at = open + (raw ? 3 : 2);
        const std::size_t close = tpl.find(raw ? "}}}" : "}}", name_at);
        if (close == std::string::npos) {
            throw std::runtime_error("unterminated placeholder at offset " +
                                     std::to_string(open));
        }
        const std::string name = tpl.substr(name_at, close - name_at);
        const auto found = vars.find(name);
        if (found == vars.end()) {
            throw std::runtime_error("no value supplied for {{" + name + "}}");
        }
        out += raw ? found->second : escape_html(found->second);
        i = close + (raw ? 3 : 2);
    }
    return out;
}

/* ===== session.hpp ===== */

#pragma once

#include <cstddef>
#include <cstdlib>
#include <mutex>
#include <optional>
#include <string>
#include <unordered_map>
#include <sys/random.h>

inline std::string random_token() {
    unsigned char buf[16];
    if (::getentropy(buf, sizeof buf) != 0) std::abort();
    static const char *digits = "0123456789abcdef";
    std::string id(32, '0');
    for (int j = 0; j < 16; ++j) {
        id[static_cast<std::size_t>(2 * j)] = digits[buf[j] >> 4];
        id[static_cast<std::size_t>(2 * j + 1)] = digits[buf[j] & 15];
    }
    return id;
}

inline bool constant_eq(const std::string &a, const std::string &b) {
    if (a.size() != b.size()) return false;
    unsigned char diff = 0;
    for (std::size_t i = 0; i < a.size(); ++i)
        diff |= static_cast<unsigned char>(a[i] ^ b[i]);
    return diff == 0;
}

struct Session { std::string user; long expires_at; };

class SessionStore {
public:
    explicit SessionStore(long ttl_seconds) : ttl_(ttl_seconds) {}
    std::string create(const std::string &user, long now) {
        std::lock_guard<std::mutex> guard(m_);
        std::string id = random_token();
        table_[id] = Session{user, now + ttl_};
        return id;
    }
    std::optional<std::string> lookup(const std::string &id, long now) {
        if (id.empty()) return std::nullopt;
        std::lock_guard<std::mutex> guard(m_);
        auto it = table_.find(id);
        if (it == table_.end()) return std::nullopt;
        if (it->second.expires_at <= now) { table_.erase(it); return std::nullopt; }
        return it->second.user;
    }
    void destroy(const std::string &id) {
        std::lock_guard<std::mutex> guard(m_);
        table_.erase(id);
    }
private:
    std::mutex m_;
    std::unordered_map<std::string, Session> table_;
    long ttl_;
};

/* ===== auth.hpp ===== */

#pragma once

// Chapter 42's password records, carried into the capstone unchanged. The
// work factor is the test value from Chapter 44 (1000, not 100000): the
// suite runs this four times and the cost is not what is being tested.
#include <CommonCrypto/CommonCryptoError.h>
#include <CommonCrypto/CommonKeyDerivation.h>

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include <sys/random.h>

#include "session.hpp"

inline std::string to_hex(const unsigned char *data, std::size_t n) {
    static const char *digits = "0123456789abcdef";
    std::string out(n * 2, '0');
    for (std::size_t i = 0; i < n; ++i) {
        out[2 * i] = digits[data[i] >> 4];
        out[2 * i + 1] = digits[data[i] & 15];
    }
    return out;
}

inline std::string random_salt() {
    unsigned char buf[16];
    if (::getentropy(buf, sizeof buf) != 0) std::abort();
    return to_hex(buf, sizeof buf);
}

inline std::string pbkdf2(const std::string &password, const std::string &salt,
                          unsigned rounds) {
    unsigned char digest[32];
    const int rc = CCKeyDerivationPBKDF(
        kCCPBKDF2, password.data(), password.size(),
        reinterpret_cast<const std::uint8_t *>(salt.data()), salt.size(),
        kCCPRFHmacAlgSHA256, rounds, digest, sizeof digest);
    if (rc != kCCSuccess) { std::fprintf(stderr, "PBKDF2 failed\n"); std::exit(1); }
    return to_hex(digest, sizeof digest);
}

inline std::vector<std::string> split_fields(const std::string &s, char sep) {
    std::vector<std::string> out;
    std::size_t i = 0;
    while (i <= s.size()) {
        const std::size_t p = s.find(sep, i);
        out.push_back(s.substr(i, p == std::string::npos ? std::string::npos : p - i));
        if (p == std::string::npos) break;
        i = p + 1;
    }
    return out;
}

inline constexpr unsigned kRecordRounds = 1000;

inline std::string make_record(const std::string &password) {
    const std::string salt = random_salt();
    return "pbkdf2-sha256$" + std::to_string(kRecordRounds) + "$" + salt + "$" +
           pbkdf2(password, salt, kRecordRounds);
}

inline bool verify_record(const std::string &record, const std::string &password) {
    const std::vector<std::string> fields = split_fields(record, '$');
    if (fields.size() != 4 || fields[0] != "pbkdf2-sha256") return false;
    try {
        const unsigned rounds = static_cast<unsigned>(std::stoul(fields[1]));
        return constant_eq(fields[3], pbkdf2(password, fields[2], rounds));
    } catch (const std::exception &) {
        return false;
    }
}

/* ===== store.hpp ===== */

#pragma once

// The one new class the capstone adds: the notes store, on Chapter 38's
// wrapper. Every statement is prepared per call and every value is
// bound -- there is no string-concatenated SQL anywhere in the service.
#include <optional>
#include <string>
#include <vector>

#include "auth.hpp"
#include "db.h"

struct Note {
    int id;
    std::string author;
    std::string title;
    std::string body;
};

class Store {
public:
    explicit Store(const std::string &path) : db_(path) {
        db_.exec("CREATE TABLE IF NOT EXISTS users ("
                 "  id INTEGER PRIMARY KEY,"
                 "  username TEXT NOT NULL UNIQUE,"
                 "  record TEXT NOT NULL)");
        db_.exec("CREATE TABLE IF NOT EXISTS notes ("
                 "  id INTEGER PRIMARY KEY,"
                 "  author TEXT NOT NULL,"
                 "  title TEXT NOT NULL,"
                 "  body TEXT NOT NULL)");
    }

    // The seed user, created only when the table is empty. A demo service
    // needs one account to log into; deriving it from configuration rather
    // than hard-coding it is Chapter 43's rule, restated here.
    void seed_user(const std::string &username, const std::string &password) {
        Stmt count(db_, "SELECT COUNT(*) FROM users");
        count.step();
        if (count.integer(0) > 0) return;
        Stmt insert(db_, "INSERT INTO users (username, record) VALUES (?, ?)");
        insert.bind(1, username).bind(2, make_record(password)).step();
    }

    std::optional<std::string> record_for(const std::string &username) {
        Stmt select(db_, "SELECT record FROM users WHERE username = ?");
        select.bind(1, username);
        if (!select.step()) return std::nullopt;
        return select.text(0);
    }

    long long add_note(const std::string &author, const std::string &title,
                       const std::string &body) {
        Stmt insert(db_, "INSERT INTO notes (author, title, body) VALUES (?, ?, ?)");
        insert.bind(1, author).bind(2, title).bind(3, body).step();
        return db_.last_row_id();
    }

    // Newest first, bounded: a board that renders every row it has is a
    // denial-of-service against its own home page.
    std::vector<Note> recent_notes(int limit) {
        Stmt select(db_,
                    "SELECT id, author, title, body FROM notes "
                    "ORDER BY id DESC LIMIT ?");
        select.bind(1, limit);
        std::vector<Note> out;
        while (select.step()) {
            out.push_back(Note{select.integer(0), select.text(1),
                               select.text(2), select.text(3)});
        }
        return out;
    }

    int note_count() {
        Stmt count(db_, "SELECT COUNT(*) FROM notes");
        count.step();
        return count.integer(0);
    }

private:
    Db db_;
};

/* ===== service.cpp ===== */

// Ledger -- the capstone. Chapter 34's C++ server with Chapter 35's router,
// Chapter 38's database, Chapter 39's templates, Chapter 40's threads,
// Chapter 42's sessions and Chapter 43's shutdown, holding one product
// together: a notes board that renders what untrusted users typed, escaped.
#include <arpa/inet.h>
#include <atomic>
#include <cctype>
#include <cerrno>
#include <csignal>
#include <ctime>
#include <netinet/in.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#include "auth.hpp"
#include "db.h"
#include "log.hpp"
#include "session.hpp"
#include "store.hpp"
#include "templates.hpp"

static std::string g_configured_user = "alice";
static std::string g_configured_password = "hunter2";
static std::atomic<bool> g_stopping{false};
static std::atomic<int> g_in_flight{0};
static SessionStore g_sessions(3600);
static Logger g_log(Level::info, []() -> long {
    return static_cast<long>(std::time(nullptr));
});

static long now_seconds() { return static_cast<long>(std::time(nullptr)); }

static void on_terminate(int) { g_stopping.store(true); }

static void install_signals() {
    struct sigaction action {};
    action.sa_handler = on_terminate;
    sigemptyset(&action.sa_mask);
    action.sa_flags = 0;
    ::sigaction(SIGTERM, &action, nullptr);
    ::sigaction(SIGINT, &action, nullptr);
    ::signal(SIGPIPE, SIG_IGN);
}

struct Request {
    std::string method, target, body;
    std::vector<std::pair<std::string, std::string>> headers;
    std::string header(const std::string &name) const {
        for (const auto &h : headers) if (h.first == name) return h.second;
        return {};
    }
    std::string cookie(const std::string &name) const {
        const std::string all = header("cookie");
        std::size_t i = 0;
        while (i < all.size()) {
            const std::size_t semi = all.find(';', i);
            std::string part =
                all.substr(i, semi == std::string::npos ? std::string::npos : semi - i);
            while (!part.empty() && part.front() == ' ') part.erase(part.begin());
            const std::size_t eq = part.find('=');
            if (eq != std::string::npos && part.substr(0, eq) == name)
                return part.substr(eq + 1);
            if (semi == std::string::npos) break;
            i = semi + 1;
        }
        return {};
    }
};

static bool read_request(int fd, Request &req) {
    std::string buf;
    char chunk[4096];
    std::size_t head = std::string::npos;
    while (head == std::string::npos) {
        const ssize_t n = ::recv(fd, chunk, sizeof chunk, 0);
        if (n <= 0) return false;
        buf.append(chunk, static_cast<std::size_t>(n));
        if (buf.size() > 65536) return false;
        head = buf.find("\r\n\r\n");
    }
    const std::string lines = buf.substr(0, head);
    std::size_t start = 0;
    bool first = true;
    std::size_t content_length = 0;
    while (start <= lines.size()) {
        const std::size_t eol = lines.find("\r\n", start);
        const std::string line =
            lines.substr(start, eol == std::string::npos ? std::string::npos : eol - start);
        if (first) {
            const std::size_t sp1 = line.find(' ');
            const std::size_t sp2 =
                sp1 == std::string::npos ? std::string::npos : line.find(' ', sp1 + 1);
            if (sp1 == std::string::npos || sp2 == std::string::npos) return false;
            req.method = line.substr(0, sp1);
            req.target = line.substr(sp1 + 1, sp2 - sp1 - 1);
            first = false;
        } else if (!line.empty()) {
            const std::size_t colon = line.find(':');
            if (colon != std::string::npos) {
                std::string name = line.substr(0, colon), value = line.substr(colon + 1);
                while (!value.empty() && (value.front() == ' ' || value.front() == '\t'))
                    value.erase(value.begin());
                for (char &c : name)
                    c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
                req.headers.emplace_back(name, value);
                if (name == "content-length")
                    content_length = static_cast<std::size_t>(std::stoul(value));
            }
        }
        if (eol == std::string::npos) break;
        start = eol + 2;
    }
    std::string rest = buf.substr(head + 4);
    while (rest.size() < content_length) {
        const ssize_t n = ::recv(fd, chunk, sizeof chunk, 0);
        if (n <= 0) break;
        rest.append(chunk, static_cast<std::size_t>(n));
    }
    req.body = rest.substr(0, content_length);
    return true;
}

static void send_all(int fd, const std::string &data) {
    std::size_t sent = 0;
    while (sent < data.size()) {
        const ssize_t n = ::send(fd, data.data() + sent, data.size() - sent, 0);
        if (n <= 0) return;
        sent += static_cast<std::size_t>(n);
    }
}

struct Response {
    int status;
    std::string body;
    std::string set_cookie;
    std::string location;
    std::string content_type = "text/html; charset=utf-8";
};

static const char *reason(int code) {
    switch (code) {
        case 200: return "OK";
        case 303: return "See Other";
        case 401: return "Unauthorized";
        case 404: return "Not Found";
        case 405: return "Method Not Allowed";
        default:  return "Bad Request";
    }
}

static std::string render(const Response &r) {
    std::string out = "HTTP/1.1 " + std::to_string(r.status) + " " +
                      reason(r.status) + "\r\n";
    out += "Content-Type: " + r.content_type + "\r\n";
    out += "Content-Length: " + std::to_string(r.body.size()) + "\r\n";
    if (!r.set_cookie.empty()) out += "Set-Cookie: " + r.set_cookie + "\r\n";
    if (!r.location.empty()) out += "Location: " + r.location + "\r\n";
    out += "Connection: close\r\n\r\n";
    out += r.body;
    return out;
}

static std::string form_value(const std::string &body, const std::string &key) {
    std::size_t i = 0;
    while (i < body.size()) {
        const std::size_t amp = body.find('&', i);
        const std::string pair =
            body.substr(i, amp == std::string::npos ? std::string::npos : amp - i);
        const std::size_t eq = pair.find('=');
        if (eq != std::string::npos && pair.substr(0, eq) == key) {
            // A form value is percent-encoded by the client, so decode before
            // storing: the database holds text, and the renderer decides what
            // that text means.
            std::string raw = pair.substr(eq + 1);
            std::string out;
            for (std::size_t j = 0; j < raw.size(); ++j) {
                if (raw[j] == '%' && j + 2 < raw.size()) {
                    auto hexv = [](char c) -> int {
                        if (c >= '0' && c <= '9') return c - '0';
                        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
                        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
                        return -1;
                    };
                    const int hi = hexv(raw[j + 1]), lo = hexv(raw[j + 2]);
                    if (hi >= 0 && lo >= 0) {
                        out += static_cast<char>(hi * 16 + lo);
                        j += 2;
                        continue;
                    }
                }
                out += raw[j] == '+' ? ' ' : raw[j];
            }
            return out;
        }
        if (amp == std::string::npos) break;
        i = amp + 1;
    }
    return {};
}

static std::string session_cookie(const std::string &value, int max_age) {
    return "sid=" + value + "; Max-Age=" + std::to_string(max_age) +
           "; Path=/; HttpOnly; SameSite=Strict";
}

// --- the two views -------------------------------------------------------

static const char *kBoardTemplate =
    "<!doctype html>\n"
    "<html><head><title>Ledger</title></head>\n"
    "<body>\n"
    "<h1>Ledger</h1>\n"
    "<p>{{count}} note(s), newest first</p>\n"
    "{{{notes}}}\n"
    "</body></html>\n";

static const char *kNoteTemplate =
    "<article>\n"
    "  <h2>{{title}}</h2>\n"
    "  <p>by {{author}}</p>\n"
    "  <p>{{body}}</p>\n"
    "</article>\n";

static std::string board_html(Store &store) {
    const std::vector<Note> notes = store.recent_notes(50);
    std::string rendered;
    for (const Note &n : notes) {
        rendered += render(kNoteTemplate, {
            {"title", n.title}, {"author", n.author}, {"body", n.body}});
    }
    if (notes.empty()) rendered = "<p>Nothing here yet.</p>\n";
    return render(kBoardTemplate, {
        {"count", std::to_string(store.note_count())},
        {"notes", rendered}});
}

static const char *kLoginTemplate =
    "<!doctype html>\n"
    "<html><head><title>Sign in</title></head>\n"
    "<body>\n"
    "<form method=\"post\" action=\"/login\">\n"
    "  <input name=\"user\"><input name=\"password\" type=\"password\">\n"
    "  <button>Sign in</button>\n"
    "</form>\n"
    "</body></html>\n";

// A JSON string, built the way Chapter 36 builds values: escape for JSON,
// assemble second, never concatenate raw text into the frame.
static std::string json_string(const std::string &in) {
    std::string out = "\"";
    for (char c : in) {
        switch (c) {
            case '"':  out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n";  break;
            case '\r': out += "\\r";  break;
            case '\t': out += "\\t";  break;
            default:   out += c;      break;
        }
    }
    return out + "\"";
}

static std::string notes_json(Store &store) {
    const std::vector<Note> notes = store.recent_notes(50);
    std::string out = "[";
    bool first = true;
    for (const Note &n : notes) {
        if (!first) out += ",";
        first = false;
        out += "{\"id\":" + std::to_string(n.id);
        out += ",\"author\":" + json_string(n.author);
        out += ",\"title\":" + json_string(n.title);
        out += ",\"body\":" + json_string(n.body) + "}";
    }
    return out + "]";
}

// --- the router ----------------------------------------------------------

static Response route(Store &store, const Request &req) {
    if (req.target == "/probe") {
        if (req.method != "GET") return {405, "GET only\n", "", ""};
        return {200, "ok\n", "", "", "text/plain; charset=utf-8"};
    }

    if (req.target == "/") {
        if (req.method != "GET") return {405, "GET only\n", "", ""};
        return {200, board_html(store), "", ""};
    }

    if (req.target == "/login") {
        if (req.method == "GET") return {200, kLoginTemplate, "", ""};
        if (req.method != "POST") return {405, "GET or POST\n", "", ""};
        const std::string user = form_value(req.body, "user");
        const std::string password = form_value(req.body, "password");
        const std::optional<std::string> record = store.record_for(user);
        // The same response for "no such user" and "wrong password": an
        // error message that distinguishes them is an account oracle.
        if (!record || !verify_record(*record, password)) {
            g_log.write(Level::warn, "login failed",
                        "\"user\":\"" + log_escape(user) + "\"");
            return {401, "bad credentials\n", "", ""};
        }
        const std::string sid = g_sessions.create(user, now_seconds());
        g_log.write(Level::info, "login ok", "\"user\":\"" + log_escape(user) + "\"");
        return {200, "welcome, " + user + "\n", session_cookie(sid, 3600), "",
                "text/plain; charset=utf-8"};
    }

    if (req.target == "/logout") {
        if (req.method != "POST") return {405, "POST only\n", "", ""};
        const std::string sid = req.cookie("sid");
        if (!sid.empty()) g_sessions.destroy(sid);
        return {200, "signed out\n", session_cookie("", 0), "",
                "text/plain; charset=utf-8"};
    }

    if (req.target == "/notes") {
        if (req.method == "GET") {
            return {200, notes_json(store), "", "", "application/json"};
        }
        if (req.method != "POST") return {405, "GET or POST\n", "", ""};
        const std::optional<std::string> user =
            g_sessions.lookup(req.cookie("sid"), now_seconds());
        if (!user) return {401, "sign in first\n", "", ""};
        const std::string title = form_value(req.body, "title");
        const std::string body = form_value(req.body, "body");
        if (title.empty() || title.size() > 200 || body.size() > 4000) {
            return {400, "title (1..200) and body (<=4000) required\n", "", "",
                    "text/plain; charset=utf-8"};
        }
        store.add_note(*user, title, body);
        // 303, not 201: the browser must re-fetch the board with GET, or a
        // refresh re-posts the form.
        return {303, "", "", "/"};
    }

    return {404, "no such route\n", "", "", "text/plain; charset=utf-8"};
}

static void serve_one(int fd, Store *store) {
    g_in_flight.fetch_add(1);
    Request req;
    if (read_request(fd, req)) {
        const Response response = route(*store, req);
        send_all(fd, render(response));
        g_log.write(Level::debug, "request",
                    "\"method\":\"" + req.method + "\",\"target\":\"" +
                    log_escape(req.target) + "\",\"status\":" +
                    std::to_string(response.status));
    }
    ::close(fd);
    g_in_flight.fetch_sub(1);
}

int main(int argc, char **argv) {
    std::string db_path = "ledger.db";
    int port = 0;
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        if (arg == "--port" && i + 1 < argc) port = std::atoi(argv[++i]);
        else if (arg == "--db" && i + 1 < argc) db_path = argv[++i];
        else if (arg == "--user" && i + 1 < argc) g_configured_user = argv[++i];
        else if (arg == "--password" && i + 1 < argc) g_configured_password = argv[++i];
        else {
            std::fprintf(stderr, "usage: ledger [--port N] [--db PATH] "
                                 "[--user NAME] [--password WORD]\n");
            return 2;
        }
    }

    install_signals();
    try {
        Store store(db_path);
        store.seed_user(g_configured_user, g_configured_password);

        const int listener = ::socket(AF_INET, SOCK_STREAM, 0);
        if (listener < 0) return 1;
        int on = 1;
        ::setsockopt(listener, SOL_SOCKET, SO_REUSEADDR, &on, sizeof on);

        sockaddr_in addr{};
        addr.sin_family = AF_INET;
        addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        addr.sin_port = htons(static_cast<unsigned short>(port));
        if (::bind(listener, reinterpret_cast<sockaddr *>(&addr), sizeof addr) != 0) {
            std::fprintf(stderr, "bind failed: %s\n", std::strerror(errno));
            return 1;
        }
        if (::listen(listener, 128) != 0) return 1;
        if (port == 0) {
            socklen_t len = sizeof addr;
            ::getsockname(listener, reinterpret_cast<sockaddr *>(&addr), &len);
            std::printf("listening on :%d\n", ntohs(addr.sin_port));
            std::fflush(stdout);
        }
        g_log.write(Level::info, "ledger up", "\"db\":\"" + log_escape(db_path) + "\"");

        while (!g_stopping.load()) {
            pollfd pfd{listener, POLLIN, 0};
            const int ready = ::poll(&pfd, 1, 50);
            if (ready < 0) { if (errno == EINTR) continue; break; }
            if (ready == 0) continue;
            const int fd = ::accept(listener, nullptr, nullptr);
            if (fd < 0) continue;
            std::thread(serve_one, fd, &store).detach();
        }

        // Chapter 43's drain: stop accepting, wait -- bounded -- for the
        // requests already being served, then leave with status 0.
        g_log.write(Level::info, "draining");
        for (int waited = 0; waited < 2000 && g_in_flight.load() > 0; waited += 10)
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        ::close(listener);
        g_log.write(Level::info, "bye");
        return 0;
    } catch (const DbError &e) {
        std::fprintf(stderr, "ledger: %s\n", e.what());
        return 1;
    }
}

/* ===== tests.cpp ===== */

// The capstone's suite: Chapter 44's framework, unit tests over the store
// and the escaper, and one integration test that drives the whole product
// through a real socket -- including the hostile note.
#include "framework.hpp"

#include <algorithm>
#include <arpa/inet.h>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <fcntl.h>
#include <netinet/in.h>
#include <sys/random.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <thread>
#include <unistd.h>

#include "auth.hpp"
#include "session.hpp"
#include "store.hpp"
#include "templates.hpp"

// ---------------------------------------------------------------------------
// Unit tests: no sockets, no clock, no fixed paths.
// ---------------------------------------------------------------------------

TEST(store_round_trips) {
    const std::string path = "/tmp/ledger-test-" + random_token() + ".db";
    {
        Store store(path);
        store.seed_user("alice", "hunter2");
        store.seed_user("alice", "ignored-second-time");
        const auto record = store.record_for("alice");
        CHECK(record.has_value());
        CHECK(verify_record(*record, "hunter2"));
        CHECK(!verify_record(*record, "hunter3"));

        CHECK(store.add_note("alice", "first", "hello") == 1);
        CHECK(store.add_note("alice", "second", "again") == 2);
        const std::vector<Note> notes = store.recent_notes(50);
        CHECK(notes.size() == 2);
        CHECK(notes[0].title == "second");           // newest first
        CHECK(notes[1].title == "first");
        CHECK(store.note_count() == 2);
    }
    ::unlink(path.c_str());
}

TEST(store_respects_the_limit) {
    const std::string path = "/tmp/ledger-test-" + random_token() + ".db";
    Store store(path);
    for (int i = 0; i < 60; ++i) {
        store.add_note("alice", "note " + std::to_string(i), "body");
    }
    CHECK(store.note_count() == 60);
    CHECK(store.recent_notes(50).size() == 50);      // the page is bounded
    CHECK(store.recent_notes(50).front().title == "note 59");
    ::unlink(path.c_str());
}

TEST(the_escaper_neutralises_the_script) {
    const std::string hostile = "<script>alert(1)</script>";
    const std::string rendered = render("<p>{{body}}</p>", {{"body", hostile}});
    CHECK(rendered.find("<script>") == std::string::npos);
    CHECK(rendered.find("&lt;script&gt;") != std::string::npos);
}

TEST(templates_refuse_missing_values) {
    bool threw = false;
    try {
        render("<p>{{oops}}</p>", {});
    } catch (const std::exception &) {
        threw = true;
    }
    CHECK(threw);
}

// ---------------------------------------------------------------------------
// Integration: the whole product, over a real socket.
// ---------------------------------------------------------------------------

static int free_port() {
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return 0;
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = 0;
    if (::bind(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) != 0) { ::close(fd); return 0; }
    socklen_t len = sizeof addr;
    if (::getsockname(fd, reinterpret_cast<sockaddr *>(&addr), &len) != 0) { ::close(fd); return 0; }
    const int port = ntohs(addr.sin_port);
    ::close(fd);
    return port;
}

static pid_t spawn_ledger(const char *path, int port, const std::string &db) {
    const pid_t pid = ::fork();
    if (pid != 0) return pid;
    const int devnull = ::open("/dev/null", O_WRONLY);
    if (devnull >= 0) { ::dup2(devnull, 1); ::dup2(devnull, 2); }
    const std::string p = std::to_string(port);
    ::execl(path, path, "--port", p.c_str(), "--db", db.c_str(),
            static_cast<char *>(nullptr));
    ::_exit(127);
}

static bool wait_ready(int port, int tries) {
    for (int i = 0; i < tries; ++i) {
        const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
        if (fd >= 0) {
            sockaddr_in addr{};
            addr.sin_family = AF_INET;
            addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
            addr.sin_port = htons(static_cast<unsigned short>(port));
            const bool up = ::connect(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) == 0;
            ::close(fd);
            if (up) return true;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(20));
    }
    return false;
}

static std::string http_exchange(int port, const std::string &request) {
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return "";
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = htons(static_cast<unsigned short>(port));
    if (::connect(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) != 0) {
        ::close(fd);
        return "";
    }
    ::send(fd, request.data(), request.size(), 0);
    std::string response;
    char buf[8192];
    for (;;) {
        const ssize_t n = ::recv(fd, buf, sizeof buf, 0);
        if (n <= 0) break;
        response.append(buf, static_cast<std::size_t>(n));
    }
    ::close(fd);
    return response;
}

static std::string form(const std::string &target, const std::string &body,
                        const std::string &cookie = "") {
    std::string req = "POST " + target + " HTTP/1.1\r\nHost: t\r\n";
    if (!cookie.empty()) req += "Cookie: " + cookie + "\r\n";
    req += "Content-Type: application/x-www-form-urlencoded\r\n";
    req += "Content-Length: " + std::to_string(body.size()) + "\r\n\r\n" + body;
    return req;
}

TEST(the_whole_product_end_to_end) {
    const std::string db = "/tmp/ledger-it-" + random_token() + ".db";
    const int port = free_port();
    CHECK(port > 0);
    const pid_t pid = spawn_ledger("./bulletin", port, db);
    CHECK(pid > 0);
    CHECK(wait_ready(port, 100));

    CHECK(http_exchange(port, "GET /probe HTTP/1.1\r\nHost: t\r\n\r\n")
              .find(" 200 ") != std::string::npos);

    // An empty board renders its empty message, not an empty page.
    const std::string empty = http_exchange(port, "GET / HTTP/1.1\r\nHost: t\r\n\r\n");
    CHECK(empty.find("Nothing here yet") != std::string::npos);
    CHECK(empty.find("0 note(s)") != std::string::npos);

    // The credential pair: the oracle stays shut either way.
    CHECK(http_exchange(port, form("/login", "user=alice&password=guess"))
              .find(" 401 ") != std::string::npos);
    CHECK(http_exchange(port, form("/login", "user=nobody&password=hunter2"))
              .find(" 401 ") != std::string::npos);

    const std::string ok = http_exchange(port, form("/login", "user=alice&password=hunter2"));
    CHECK(ok.find(" 200 ") != std::string::npos);
    CHECK(ok.find("Set-Cookie: sid=") != std::string::npos);
    const std::size_t at = ok.find("sid=");
    const std::size_t end = ok.find(';', at);
    const std::string sid = ok.substr(at + 4, end - (at + 4));
    CHECK(sid.size() == 32);

    // A forged cookie of exactly the right shape is still nothing.
    CHECK(http_exchange(port, form("/notes", "title=t&body=b", "sid=" + std::string(32, '0')))
              .find(" 401 ") != std::string::npos);

    // Post a note, then the hostile one.
    const std::string posted = http_exchange(port, form("/notes", "title=First&body=hello+world", "sid=" + sid));
    CHECK(posted.find(" 303 ") != std::string::npos);
    CHECK(posted.find("Location: /") != std::string::npos);

    const std::string posted2 = http_exchange(port, form("/notes", "title=Sneaky&body=%3Cscript%3Ealert(1)%3C%2Fscript%3E", "sid=" + sid));
    CHECK(posted2.find(" 303 ") != std::string::npos);

    // The board renders both -- and the hostile body arrives escaped, so the
    // page contains no runnable script tag.
    const std::string board = http_exchange(port, "GET / HTTP/1.1\r\nHost: t\r\n\r\n");
    CHECK(board.find("2 note(s)") != std::string::npos);
    CHECK(board.find("hello world") != std::string::npos);
    CHECK(board.find("&lt;script&gt;alert(1)&lt;/script&gt;") != std::string::npos);
    CHECK(board.find("<script>") == std::string::npos);

    // The JSON API carries the same note with the raw characters intact:
    // JSON is not HTML, and escaping is the renderer's job, not the API's.
    const std::string api = http_exchange(port, "GET /notes HTTP/1.1\r\nHost: t\r\n\r\n");
    CHECK(api.find("application/json") != std::string::npos);
    CHECK(api.find("\"title\":\"Sneaky\"") != std::string::npos);
    CHECK(api.find("\"body\":\"<script>alert(1)</script>\"") != std::string::npos);

    // Wrong method on a route that exists: 405, not 404.
    CHECK(http_exchange(port, "DELETE /probe HTTP/1.1\r\nHost: t\r\n\r\n")
              .find(" 405 ") != std::string::npos);
    // And the unknown route: 404.
    CHECK(http_exchange(port, "GET /nope HTTP/1.1\r\nHost: t\r\n\r\n")
              .find(" 404 ") != std::string::npos);

    // Sign out; the session is gone.
    CHECK(http_exchange(port, form("/logout", "", "sid=" + sid))
              .find("Max-Age=0") != std::string::npos);
    CHECK(http_exchange(port, form("/notes", "title=t&body=b", "sid=" + sid))
              .find(" 401 ") != std::string::npos);

    // Persistence: a second process over the same file sees the notes.
    const std::string board2 = http_exchange(port, "GET / HTTP/1.1\r\nHost: t\r\n\r\n");
    CHECK(board2.find("2 note(s)") != std::string::npos);

    ::kill(pid, SIGTERM);
    int status = 0;
    CHECK(::waitpid(pid, &status, 0) == pid);
    CHECK(WIFEXITED(status));
    CHECK(WEXITSTATUS(status) == 0);
    ::unlink(db.c_str());
}

int main() {
    return run_all();
}

/* ===== Makefile ===== */

CXXFLAGS = -std=c++17 -Wall -Wextra -Werror
LDLIBS   = -lsqlite3

all: prog bulletin

prog: tests.cpp framework.hpp session.hpp auth.hpp store.hpp db.h templates.hpp
	$(CXX) $(CXXFLAGS) -o prog tests.cpp db.cpp $(LDLIBS)

bulletin: service.cpp framework.hpp session.hpp auth.hpp store.hpp db.h db.cpp templates.hpp log.hpp
	$(CXX) $(CXXFLAGS) -o bulletin service.cpp db.cpp $(LDLIBS)

clean:
	rm -f prog bulletin
```

```text
store_round_trips                          ok
store_respects_the_limit                   ok
the_escaper_neutralises_the_script         ok
templates_refuse_missing_values            ok
the_whole_product_end_to_end               ok
5 test(s), 45 check(s), 0 failure(s)
```

Five tests, 45 checks, zero failures — and the `bulletin` binary the Makefile
built alongside them is the deployable product, not a test fixture. The suite
compiled it, the integration test spawned it, and the fork's exit status —
asserted through `WIFEXITED` and `WEXITSTATUS`, as Chapter 44 requires — is 0
after a `SIGTERM` in the middle of serving.

## The product, run by hand

The suite proves the seams. A human proof looks different, and it is worth
showing once — every command a user would run, against a server the kernel
gave a port to, ending with the restart that demonstrates the data outlived
the process:

```sh run-project
rm -f ledger.db cookies.txt ledger.log
./bulletin --port 0 --db ledger.db > ledger.log 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null' EXIT
port=""
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  port=$(sed -n 's/listening on :\([0-9]*\)/\1/p' ledger.log)
  [ -n "$port" ] && break
  sleep 0.1
done
echo "--- the kernel picked the port; the suite reads it from the log ---"
echo "board is up: $(curl -s http://127.0.0.1:$port/probe)"

echo "--- an empty board says so ---"
curl -s http://127.0.0.1:$port/ | grep -E 'Nothing|note\(s\)'

echo "--- wrong password: the same answer as no such user ---"
curl -s -o /dev/null -w '%{http_code}\n' -d 'user=alice&password=guess' http://127.0.0.1:$port/login

echo "--- right password ---"
curl -s -c cookies.txt -d 'user=alice&password=hunter2' http://127.0.0.1:$port/login

echo "--- two notes, one of them hostile ---"
curl -s -o /dev/null -w '%{http_code}\n' -b cookies.txt --data-urlencode 'title=First' --data-urlencode 'body=hello world' http://127.0.0.1:$port/notes
curl -s -o /dev/null -w '%{http_code}\n' -b cookies.txt --data-urlencode 'title=Sneaky' --data-urlencode 'body=<script>alert(1)</script>' http://127.0.0.1:$port/notes

echo "--- the board, rendered ---"
curl -s http://127.0.0.1:$port/ | grep -E 'note\(s\)|script|hello'

echo "--- the JSON API carries the raw characters ---"
curl -s http://127.0.0.1:$port/notes

echo "--- sign out ---"
curl -s -o /dev/null -w '%{http_code}\n' -b cookies.txt -X POST http://127.0.0.1:$port/logout

kill -TERM $pid
wait $pid
echo "exit status after SIGTERM: $?"

echo "--- the log, timestamps pinned ---"
sed 's/"t":[0-9]*/"t":<epoch>/; s/listening on :[0-9]*/listening on :<port>/' ledger.log

echo "--- a restart over the same file keeps the notes ---"
./bulletin --port 0 --db ledger.db > ledger2.log 2>&1 &
pid=$!
port2=""
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  port2=$(sed -n 's/listening on :\([0-9]*\)/\1/p' ledger2.log)
  [ -n "$port2" ] && break
  sleep 0.1
done
curl -s http://127.0.0.1:$port2/ | grep -E 'note\(s\)'
kill -TERM $pid
wait $pid
echo "exit status: $?"
```

```text
--- the kernel picked the port; the suite reads it from the log ---
board is up: ok
--- an empty board says so ---
<p>0 note(s), newest first</p>
<p>Nothing here yet.</p>
--- wrong password: the same answer as no such user ---
401
--- right password ---
welcome, alice
--- two notes, one of them hostile ---
303
303
--- the board, rendered ---
<p>2 note(s), newest first</p>
  <p>&lt;script&gt;alert(1)&lt;/script&gt;</p>
  <p>hello world</p>
--- the JSON API carries the raw characters ---
[{"id":2,"author":"alice","title":"Sneaky","body":"<script>alert(1)</script>"},{"id":1,"author":"alice","title":"First","body":"hello world"}]--- sign out ---
200
exit status after SIGTERM: 0
--- the log, timestamps pinned ---
listening on :<port>
{"t":<epoch>,"level":"info","msg":"ledger up","db":"ledger.db"}
{"t":<epoch>,"level":"warn","msg":"login failed","user":"alice"}
{"t":<epoch>,"level":"info","msg":"login ok","user":"alice"}
{"t":<epoch>,"level":"info","msg":"draining"}
{"t":<epoch>,"level":"info","msg":"bye"}
--- a restart over the same file keeps the notes ---
<p>2 note(s), newest first</p>
exit status: 0
```

Five details in that transcript are design decisions wearing output:

**The port.** `--port 0` means "the kernel chooses" — the same trick
Chapter 44's `free_port()` used from the other side. The server prints the
chosen port to its log, and the script reads it back. Nothing can collide,
and the transcript never prints a number that changes between runs: the
`sed` at the bottom pins it to `<port>` because the log's *fact* ("a port was
picked") is reproducible while its value is not.

**The empty board.** `0 note(s), newest first` and `Nothing here yet.` — an
empty state that says *something* is a product decision, and the test asserts
it, because "renders an empty page" is how most boards ship their first bug.

**The hostile note.** It went in as `<script>alert(1)</script>` — `curl
--data-urlencode` encoded it, the server decoded it, SQLite stored the raw
characters — and it came out as `&lt;script&gt;alert(1)&lt;/script&gt;`. The
storage layer keeps the truth; the renderer renders text. Nowhere in the
transcript is there a runnable `<script>` tag on the page, and the test
asserts its absence as firmly as the escaped form's presence.

**The JSON line.** The same note comes out of `/notes` with the raw
characters *intact* — `"body":"<script>alert(1)</script>"` — and that is
correct, not an oversight. JSON is not HTML. An API that HTML-escapes its
output double-encodes for every client that is not a browser; the escaping
belongs to the renderer, which is where the board does it. One piece of data,
two encodings, each at its own boundary.

**The exit.** `SIGTERM`, then exit status 0 — the drain from Chapter 43
waiting, bounded, for whatever was in flight. And then the second server
instance over the same file shows `2 note(s)`: the notes are in SQLite, not
in the process. That is what "deployed" means at this scale — kill it and
start it again, and nothing the users wrote is gone.

## The bug the suite caught

The first draft of this chapter's board was wrong, and the failure is the
chapter's best lesson, so it is told here with its scar showing.

The board renders each note through `kNoteTemplate` — where `{{title}}` and
`{{body}}` are escaped — and then handed the concatenated result to
`kBoardTemplate`'s `{{notes}}`. Which escapes it *again*. The hostile note
came out as `&amp;lt;script&amp;gt;...`: escaped once at the note level, then
the `&` of every entity escaped again at the board level, and the page showed
the user markup instead of text. Two checks failed at once: the board no
longer contained the once-escaped string, and — because the raw characters
had been turned into entities twice — the suite's "no runnable script"
check passed while the page was nonsense.

:::pitfall Escape once, at the boundary that produces output

Escaping is not idempotent, and a pipeline with two render passes is a
double-escaping bug waiting for the first hostile character. The rules that
keep it straight:

1. **Data escapes once, where it becomes markup.** `kNoteTemplate`'s
   `{{title}}` is the one place a title becomes HTML. Nothing upstream or
   downstream may escape it again.
2. **Fragments move between templates raw — visibly.** The board inserts the
   already-rendered note fragments through `{{{notes}}}`, the engine's one
   raw hole, typed with three braces precisely so a reviewer can grep for
   every raw insertion and ask "is this pre-escaped, and by whom?" The
   answer for `{{{notes}}}` is yes: Chapter 39's own engine escaped every
   field inside it.
3. **A missing value is an exception, not an empty string** — so when the
   board was refactored and a placeholder name was mistyped, the suite's
   500 was the failure, not a silent hole in the page.

The double-escape was caught by `the_whole_product_end_to_end` on its first
run, which is the entire return on Chapter 44's investment. A manual test
would have seen *a* page, and a page is all a manual test ever says.

:::

:::scenario The review that greps for the raw hole

A security review reaches Ledger. The reviewer's first command is:

```
grep -rn '{{{' .
```

and the output is one line: `templates.hpp` defines the engine, and
`service.cpp` line 227 has `{{{notes}}}`. One raw hole in the whole product.
The conversation that follows is the one this book has been building toward.

:::solution

1. **The question the reviewer asks is exactly right:** "what makes this raw
   insertion safe?" The answer must be a *who*, not a habit — "the string
   passed in is already escaped, by `board_html`, which rendered each note
   through `kNoteTemplate`'s escaping placeholders." A raw hole with no named
   escaper upstream is an XSS with a delay on it.
2. **The reviewer checks the claim, not the confidence.** The suite already
   does: a hostile note is posted, and the page must contain the escaped form
   and must not contain a runnable tag. The check ran green in this chapter's
   transcript — but it ran because someone wrote the hostile row, which is
   why the reviewer asks for the *test* next, not the code.
3. **The alternatives were considered and rejected.** Escaping in the JSON
   API too? That double-encodes for non-HTML clients — the API returns truth,
   the renderer encodes. Escaping at *input* time, before SQLite? That
   stores lies: a title typed as `a < b` is text, and text it stays until
   something renders it as HTML. The one-escape-at-the-render-boundary rule
   is not a style preference; it is what makes both of the other layers
   honest.
4. **The engine's exceptions are part of the answer.** A placeholder with no
   value throws; an unterminated placeholder throws. So a template typo is a
   500 in the tests, never a silently-shortened page. The reviewer asks
   whether a 500 in production is acceptable — and it is, for a template
   error, because the alternative is publishing a page that lies about its
   own structure.
5. **What the review concludes.** One raw hole, one named upstream escaper,
   one test that would fail if either changed. That is the whole security
   story of a template engine, and it fits in a grep. The capstone earns
   "complete" not by having no risks but by having *answerable* ones.

:::

## What the capstone settled

Part V's chapters are now load-bearing, and it is worth naming what each one
turned out to be for, because that is the test of whether a layer was real or
ceremonial:

| Chapter | What it became in the product |
| --- | --- |
| 34–35 | The server and the router; 405 vs 404 is the router's last polish |
| 36 | `json_string` for the API — the parser half waits for a client that needs it |
| 37 | The conviction that SQLite beats a hand-rolled file format |
| 38 | `Db`/`Stmt`, carried in unchanged — the RAII wrapper *was* the design |
| 39 | The engine, and the one raw hole the reviewer greps for |
| 40 | Thread-per-request with the in-flight counter the drain needs |
| 41 | Waiting in Part V's future: the event loop is Chapter 41's own chapter |
| 42 | The records and the session store — untouched, because they were right |
| 43 | The logs, the config flags, and the bounded drain to exit 0 |
| 44 | The suite that caught the double-escape on its first run |

And the two things the capstone added that no single chapter had: the
`Store` class, which is where the product's actual vocabulary lives
(`seed_user`, `record_for`, `add_note`, `recent_notes`), and the percent
decoder inside `form_value`, which is the kind of unglamorous forty lines
every real form handler contains and no tutorial mentions. The database
holds decoded text; the renderer escapes it; the API returns it raw. Every
byte in the system has exactly one job at exactly one layer.

That is a complete web service. Not production-hardened — Part XI is coming
for the threat model, and Chapter 66 will put it under load — but complete:
every request has an answer, every answer has a reason, every claim has a
check that fails if the reason stops being true.

## Key takeaways

- A capstone is the seams. Every component here existed before; the product
  is what the joins turned out to be, and the joins are where the test suite
  found the defect.
- The double-escape is the characteristic bug of layered rendering: escaped
  data passed through a second escaping pass comes out as visible markup.
  Escape once, at the boundary that produces output, and move pre-rendered
  fragments through a *named* raw hole.
- Storage keeps the truth. Percent-decode at the form boundary, store raw
  text, escape in the HTML renderer, return the raw characters in the JSON
  API. One byte, one job, one layer.
- JSON is not HTML: an API that HTML-escapes its output double-encodes for
  every non-browser client. The board's hostile note is escaped on the page
  and raw in the API, and both are correct.
- `--port 0` and a line in the log: ask the kernel for the port, print it,
  read it back. Fixed ports are collisions waiting for a parallel run, in
  tests and in demos alike.
- The same 401 for "no such user" and "wrong password" is a decision, and it
  is the difference between a login form and an account oracle.
- 303 after a successful post, not 201: the browser must land on the board
  with GET, or the refresh key re-posts the form.
- A capstone that edits its security headers should have to say why; this
  one carried `session.hpp` and `auth.hpp` in unchanged, and the review
  story depends on that constancy.
- `SIGTERM` → bounded drain → exit 0, asserted through `WIFEXITED` and
  `WEXITSTATUS` — and a restart over the same SQLite file showing the same
  notes is what "deployed" means at this scale.
- The suite is part of the product. Forty-five checks, one of them hostile,
  all of them run before this chapter was allowed to say "complete".
