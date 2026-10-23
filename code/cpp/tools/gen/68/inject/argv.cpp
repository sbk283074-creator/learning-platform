// Chapter 68 -- inject/argv.cpp
//
// The same nine client-supplied names, put into a command two ways. In the
// first the name is *text* the shell reads; in the second it is an *argument*
// the shell never parses. The count is how many names change what runs.
//
// The command is `echo`, and every injected command is another `echo`, so
// nothing here touches the machine it runs on.
#include <cstdio>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace {

// Run an argv with no shell in the way, and collect stdout.
std::string run(const std::vector<std::string>& argv) {
    int fds[2];
    if (pipe(fds) != 0) return {};
    const pid_t pid = fork();
    if (pid == 0) {
        if (dup2(fds[1], STDOUT_FILENO) < 0) _exit(126);
        close(fds[0]);
        close(fds[1]);
        std::vector<char*> a;
        a.reserve(argv.size() + 1);
        for (const std::string& s : argv) a.push_back(const_cast<char*>(s.c_str()));
        a.push_back(nullptr);
        execvp(a[0], a.data());
        _exit(127);
    }
    close(fds[1]);
    std::string out;
    char buf[256];
    ssize_t n = 0;
    while ((n = read(fds[0], buf, sizeof buf)) > 0) {
        out.append(buf, static_cast<std::size_t>(n));
    }
    close(fds[0]);
    int status = 0;
    waitpid(pid, &status, 0);
    return out;
}

std::size_t lines(const std::string& s) {
    std::size_t n = 0;
    for (char c : s) if (c == '\n') ++n;
    return n;
}

// The name may itself contain a newline, so print it the way a reader can read.
std::string display(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '\n') out += "\\n";
        else if (c == '\t') out += "\\t";
        else out += c;
    }
    return out;
}

}  // namespace

int main() {
    const std::vector<std::string> names = {
        "report.txt",
        "a; echo INJECTED",
        "a && echo INJECTED",
        "a || echo INJECTED",
        "a | echo INJECTED",
        "$(echo INJECTED)",
        "`echo INJECTED`",
        "a\necho INJECTED",
        "a'; echo INJECTED; '",
    };

    std::size_t interpreted = 0;
    std::size_t literal = 0;

    std::printf("%-22s %7s %7s   %s\n", "name from the client", "as text",
                "as arg", "interpreted");
    for (const std::string& name : names) {
        // (a) The name is concatenated into the command the shell reads.
        const std::string as_text = run({"sh", "-c", "echo " + name});
        // (b) The name is one argument; the shell's program text is fixed.
        const std::string as_arg = run({"sh", "-c", "echo \"$1\"", "sh", name});
        const bool differs = as_text != as_arg;
        if (differs) ++interpreted;
        // The argument form should have echoed the name back, byte for byte.
        if (as_arg == name + "\n") ++literal;
        std::printf("%-22s %7zu %7zu   %s\n", display(name).c_str(),
                    lines(as_text), lines(as_arg), differs ? "yes" : "no");
    }

    std::printf("\n");
    std::printf("names tried                                        %zu\n", names.size());
    std::printf("names that changed what ran as text                %zu\n", interpreted);
    std::printf("names that came back byte for byte as argument     %zu\n", literal);
    return 0;
}
