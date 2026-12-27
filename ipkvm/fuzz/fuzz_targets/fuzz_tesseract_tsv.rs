#![no_main]
use ipkvm_rs::vision::{parse_tesseract_tsv, NormCrop};
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let text = String::from_utf8_lossy(data);
    let (tsv, needle) = match text.split_once('\0') {
        Some((a, b)) => (a, b),
        None => (text.as_ref(), "ok"),
    };
    let _ = parse_tesseract_tsv(tsv, needle, 1920, 1080, None);
    let crop = NormCrop {
        rx: 0.1,
        ry: 0.1,
        rw: 0.5,
        rh: 0.5,
    };
    let _ = parse_tesseract_tsv(tsv, needle, 1920, 1080, Some(crop));
});
