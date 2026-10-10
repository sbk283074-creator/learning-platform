#ifndef SQUARE_HPP
#define SQUARE_HPP

// Two declarations, one name. The compiler tells them apart by the parameter
// type; the linker, which has never seen a type, needs a different symbol name.
int square(int x);
double square(double x);

#endif
