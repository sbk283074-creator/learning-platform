# The caller's symbols, recorded before the library changes.
before=$(nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort)

# The library gains a private field. Its interface did not change, so nobody
# outside needs to know -- and this script does not recompile main.o.
cat > stack.c <<'EOF'
#include "stack.h"

#include <stdlib.h>

struct Stack {
    int values[16];
    size_t top;
    int reserved[8];   /* new in this version; invisible to the caller */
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
EOF

# Rebuild the library only: stack.o and the archive. main.o is left alone.
clang -std=c17 -Wall -Wextra -Werror -c -o stack.o stack.c
ar rcs libstack.a stack.o
clang++ -o prog main.o libstack.a

after=$(nm -g main.o | awk 'NF >= 2 { print $(NF-1), $NF }' | sort)
if [ "$before" = "$after" ]; then
    echo "the caller was not recompiled, and its symbols are unchanged"
else
    echo "the caller's symbols changed, which means the interface did"
fi

echo "and the program still works:"
./prog
