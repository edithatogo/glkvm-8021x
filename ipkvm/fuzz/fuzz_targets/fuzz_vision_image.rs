#![no_main]
use ipkvm_rs::vision::{
    crop_to_png, encode_inline_jpeg, frame_diff_pct, render_grid_overlay, NormCrop,
};
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if data.len() > 65_536 {
        return;
    }
    let crop = NormCrop {
        rx: 0.0,
        ry: 0.0,
        rw: 0.5,
        rh: 0.5,
    };
    let _ = frame_diff_pct(data, data);
    let _ = render_grid_overlay(data);
    let _ = encode_inline_jpeg(data, 64);
    let _ = crop_to_png(data, crop);
});
