#ifndef SQUARE_HPP
#define SQUARE_HPP

// A declaration is a promise that the definition exists somewhere. It lives in
// square.cpp, in a different translation unit, and the linker is what joins the
// two -- which is why a missing definition is a link error and not a compile
// error.
int square(int x);

// `inline` here is a promise of a different kind: every translation unit that
// includes this header gets the same definition, and the linker is allowed to
// fold them into one. Break that promise and nothing diagnoses it.
inline int cube(int x) { return x * x * x; }

#endif
