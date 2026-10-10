// C has one name per function, so it has no way to tell two of them apart. C++
// language linkage is what makes overloading possible, and asking for C linkage
// gives that up -- the compiler says so at the declaration, not at the call.
extern "C" int measure(int x);
extern "C" double measure(double x);

int main() {
    return 0;
}
