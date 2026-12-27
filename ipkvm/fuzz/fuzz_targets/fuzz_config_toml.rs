#![no_main]
use ipkvm_rs::config::FleetConfig;
use ipkvm_rs::vision::NormCrop;
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(s) = std::str::from_utf8(data) {
        if let Ok(cfg) = toml::from_str::<FleetConfig>(s) {
            let _ = cfg.validate();
        }
        let _ = NormCrop::parse(s);
    }
});
