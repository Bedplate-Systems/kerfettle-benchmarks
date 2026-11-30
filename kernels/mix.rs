#![no_std]
#[no_mangle]
pub extern "C" fn mix(input: i32, count: i32) -> i32 {
    let mut seed = input as u32;
    for _ in 0..count {
        seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
    }
    seed as i32
}
