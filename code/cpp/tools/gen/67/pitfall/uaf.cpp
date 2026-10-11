// A use-after-free, and the only thing that notices.
//
// The token is freed, and then read through a pointer that was taken before the
// free. Nothing about the *source* is wrong on the line that reads it: the
// pointer is valid, the type is right, and the program compiles. What is wrong
// is a fact about time, and no type system in C++ carries that fact.
//
// Run this without a sanitizer and it does not crash. It reads whatever now
// occupies that block -- the chapter's shell companion does exactly that and
// records the exit code -- which is what makes it a security bug rather than a
// crash: the failure is silent, and silence is what an attacker wants.
//
// This block is a `run-san-catch`: the claim is not that the program works, but
// that the sanitizer names the defect.
#include <cstdio>
#include <cstring>

int main() {
    char* token = new char[16];
    std::strcpy(token, "s3ss10n-t0ken");
    char* alias = token;   // a second name for the same block

    delete[] token;        // the block is gone; the name is not

    // The read below is the use-after-free. It is also how a session token gets
    // logged after the session it belonged to has been destroyed.
    std::printf("the stale pointer still reads: %s\n", alias);
    return 0;
}
