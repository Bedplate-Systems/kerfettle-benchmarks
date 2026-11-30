export fn mix(seed: u32, count: i32) u32 {
    var state = seed;
    var i: i32 = 0;
    while (i < count) : (i += 1) state = state *% 1664525 +% 1013904223;
    return state;
}
