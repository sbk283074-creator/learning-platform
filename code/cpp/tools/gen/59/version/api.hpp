#ifndef API_HPP
#define API_HPP

// A public header. Two versions of the same function live side by side in one
// binary, and the choice between them is made by the caller's source rather
// than by a build flag.
namespace api {

// Inline: this is the version an unqualified api::scale gets, and the one every
// existing caller already calls. The namespace is still part of the symbol --
// inline means "you may leave the name out", not "this name does not exist".
inline namespace v1 {
int scale(int value);
}  // namespace v1

// Not inline: reachable only by spelling it out. That is what makes it safe to
// add, because nothing that compiled yesterday resolves to it.
namespace v2 {
int scale(int value);
}  // namespace v2

}  // namespace api

#endif
