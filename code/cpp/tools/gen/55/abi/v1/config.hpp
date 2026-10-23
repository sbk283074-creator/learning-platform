#ifndef CONFIG_HPP
#define CONFIG_HPP

// Version 1 of a header-only "library". There is no .so and no .a here, so
// there is no binary to update and nothing named in a build script to bump.
// Everything below is baked into whichever object file included it.
struct Config {
    int id;
    int flags;
};

// Defined in writer.cpp, which is compiled against this version.
int writer_config_size();
void consume(Config config);

#endif
