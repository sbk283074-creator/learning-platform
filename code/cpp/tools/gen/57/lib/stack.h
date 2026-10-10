#ifndef STACK_H
#define STACK_H

#include <stddef.h>

/* An opaque handle. The caller may hold a `Stack *` and pass it back, and can
   never see inside it -- the definition lives in stack.c, which the caller
   does not compile. That is what makes the library free to change its layout
   without breaking anyone. */
typedef struct Stack Stack;

/* The guard is what lets the same header be included from C and from C++. In C
   the macro is not defined and the block disappears; in C++ it tells the
   compiler to leave these names unmangled. */
#ifdef __cplusplus
extern "C" {
#endif

Stack *stack_new(void);
void   stack_push(Stack *stack, int value);
int    stack_pop(Stack *stack, int *out);   /* 0 on success, -1 when empty */
size_t stack_size(const Stack *stack);
void   stack_free(Stack *stack);

#ifdef __cplusplus
}
#endif

#endif
