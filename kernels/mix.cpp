#include <stdint.h>
#ifdef __cplusplus
extern "C"
#endif
uint32_t mix(uint32_t seed, int32_t count) {
    for (int32_t i = 0; i < count; ++i) seed = seed * 1664525u + 1013904223u;
    return seed;
}
