#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>

extern int32_t mix(int32_t, int32_t);

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    uint32_t bits = (uint32_t)strtoul(argv[1], NULL, 10);
    int32_t state;
    memcpy(&state, &bits, sizeof state);
    int count = atoi(argv[2]), repeats = atoi(argv[3]);
    clock_t start = clock();
    for (int i = 0; i < repeats; ++i) state = mix(state, count);
    printf("%u %.9f\n", (unsigned)state, (double)(clock()-start)/CLOCKS_PER_SEC);
    return 0;
}
