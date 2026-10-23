// The header only ever declares this type; the definition is in the library's
// .c file, which this translation unit never compiles. That is the whole point
// of the handle -- and it is also why the caller cannot ask how big one is.
struct Stack;

int main() {
    return static_cast<int>(sizeof(Stack));
}
