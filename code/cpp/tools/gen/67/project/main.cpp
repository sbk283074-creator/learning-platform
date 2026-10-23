#include "token.h"

#include <cstdio>

int main() {
    std::string* token = acquire_token("s3ss10n-t0ken");
    std::string* stale = token;   // a second name for the same object

    release_token(token);         // the object is gone; the name is not

    // The use-after-free. A real program does this in a log line, or in a
    // cleanup path that runs after the session it belonged to has ended.
    std::printf("the stale token reports %zu bytes\n", stale->size());
    return 0;
}
