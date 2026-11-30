#include <stdint.h>
#include <string.h>
#ifdef __cplusplus
extern "C"
#endif
int32_t mix(int32_t input, int32_t count) {
    uint32_t seed = (uint32_t)input;
    for (int32_t i = 0; i < count; ++i) seed = seed * 1664525u + 1013904223u;
    int32_t output;
    memcpy(&output, &seed, sizeof output);
    return output;
}
