export fn mix(seed: i32, count: i32) i32 {
    var state: u32 = @bitCast(seed);
    var i: i32 = 0;
    while (i < count) : (i += 1) state = state *% 1664525 +% 1013904223;
    return @bitCast(state);
}
