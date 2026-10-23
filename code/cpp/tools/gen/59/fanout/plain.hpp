#ifndef PLAIN_HPP
#define PLAIN_HPP

#include <string>
#include <vector>

// The implementation lives in the header. Every translation unit that includes
// this file -- and every file that includes one of those -- recompiles when a
// private member changes, because the member list *is* the class as far as the
// compiler is concerned.
class Plain {
public:
    int size() const;
    void add(const std::string &item);

private:
    std::vector<std::string> items_;
    std::string label_ = "plain";
};

#endif
