# Two translation units, one inline function, two different bodies. The standard
# requires an inline function to have the same definition everywhere, so this is
# an ODR violation -- and it is ill-formed with no diagnostic required, which is
# the part that costs people a weekend.
cat > a.cpp <<'EOF'
inline int unit() { return 1; }
int a() { return unit(); }
EOF

cat > b.cpp <<'EOF'
inline int unit() { return 2; }
int b() { return unit(); }
EOF

cat > probe.cpp <<'EOF'
#include <cstdio>
int a();
int b();
int main() {
    // Only whether the two units agree is printed. WHICH definition won is the
    // linker's business and is not a value to build anything on.
    const bool agree = a() == b();
    std::printf("the two translation units agree: %s\n", agree ? "yes" : "no");
    return 0;
}
EOF

# The verdict is computed from the runs rather than asserted, so a compiler that
# changed its mind would change the transcript instead of contradicting it.
previous=""
verdict="the same source gives the same answer at every optimisation level"
for opt in -O0 -O1 -O2; do
    out=$(clang++ -std=c++17 "$opt" -Wall -Wextra -o probe probe.cpp a.cpp b.cpp && ./probe)
    printf -- "%s  %s\n" "$opt" "$out"
    if [ -n "$previous" ] && [ "$previous" != "$out" ]; then
        verdict="the same source gives different answers at different levels: yes"
    fi
    previous="$out"
done
echo "$verdict"
