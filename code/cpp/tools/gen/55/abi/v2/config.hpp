#ifndef CONFIG_HPP
#define CONFIG_HPP

// Version 2 of the same header, with one field widened. Nothing was renamed and
// nothing was removed, so a reader who only looks at the field names sees a
// compatible change.
struct Config {
    int id;
    long long flags;
};

int writer_config_size();
int reader_config_size();
void consume(Config config);

#endif
