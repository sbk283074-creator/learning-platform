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

at_o0=$(clang++ -std=c++17 -O0 -Wall -Wextra -o probe probe.cpp a.cpp b.cpp && ./probe)
at_o2=$(clang++ -std=c++17 -O2 -Wall -Wextra -o probe probe.cpp a.cpp b.cpp && ./probe)

printf -- "-O0  %s\n" "$at_o0"
printf -- "-O2  %s\n" "$at_o2"
if [ "$at_o0" = "$at_o2" ]; then
    echo "the same source built two ways agrees with itself"
else
    echo "the same source built two ways disagrees with itself: yes"
fi
