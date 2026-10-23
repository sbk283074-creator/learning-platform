#include "stack.h"

#include <stdlib.h>

/* The definition the caller never sees. Nothing about this struct is part of
   the interface, so it can grow without anyone recompiling. */
struct Stack {
    int values[16];
    size_t top;
};

Stack *stack_new(void) {
    Stack *stack = malloc(sizeof(Stack));
    if (stack == NULL) {
        return NULL;
    }
    stack->top = 0;
    return stack;
}

void stack_push(Stack *stack, int value) {
    if (stack != NULL && stack->top < 16) {
        stack->values[stack->top] = value;
        stack->top += 1;
    }
}

int stack_pop(Stack *stack, int *out) {
    if (stack == NULL || stack->top == 0) {
        return -1;
    }
    stack->top -= 1;
    *out = stack->values[stack->top];
    return 0;
}

size_t stack_size(const Stack *stack) {
    return stack == NULL ? 0 : stack->top;
}

void stack_free(Stack *stack) {
    free(stack);
}
