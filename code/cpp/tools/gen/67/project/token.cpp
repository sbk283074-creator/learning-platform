#include "token.h"

std::string* acquire_token(const std::string& value) {
    return new std::string(value);
}

void release_token(std::string* token) {
    delete token;
}
