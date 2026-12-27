#![no_main]
use ipkvm_rs::config::FleetConfig;
use ipkvm_rs::mcp::serve_io;
use libfuzzer_sys::fuzz_target;
use std::io::{self, BufReader};

fuzz_target!(|data: &[u8]| {
    let cfg = FleetConfig::default();
    let mut reader = BufReader::new(data);
    let _ = serve_io(&cfg, &mut reader, &mut io::sink());
});
