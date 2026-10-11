#pragma once

#include <string>

// A session token. The caller owns it once acquired, and owns the obligation to
// release it exactly once.
std::string* acquire_token(const std::string& value);
void release_token(std::string* token);
