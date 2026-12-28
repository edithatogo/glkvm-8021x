use ipkvm_rs::config::FleetConfig;
use ipkvm_rs::coords::normalized_to_hid;
use ipkvm_rs::mcp::serve_io;
use ipkvm_rs::vision::{
    NormCrop, crop_to_png, encode_inline_jpeg, frame_diff_pct, parse_tesseract_tsv,
    render_grid_overlay,
};
use std::io::{self, BufReader};

struct XorShift64(u64);

impl XorShift64 {
    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }

    fn next_bytes(&mut self, max_len: usize) -> Vec<u8> {
        let len = (self.next_u64() as usize) % (max_len + 1);
        (0..len).map(|_| (self.next_u64() & 0xFF) as u8).collect()
    }
}

#[test]
fn fuzz_smoke_adversarial_and_mutated_inputs() {
    let cfg = FleetConfig::default();

    // Crafted MCP framed/line adversarial inputs.
    let mcp_cases: &[&[u8]] = &[
        b"",
        b"\n\n\r\n",
        b"Content-Length: -1\r\n\r\n{}",
        b"Content-Length: abc\r\n\r\n{}",
        b"Content-Length: 999999999999999999999\r\n\r\n{}",
        b"Content-Length: 16777216\r\n\r\n{}",
        b"Content-Length: 5\r\n\r\n{",
        b"\xff\xfe\xfd\x00not-json\n",
        b"{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":123}\n",
    ];
    for case in mcp_cases {
        let mut reader = BufReader::new(*case);
        let _ = serve_io(&cfg, &mut reader, &mut io::sink());
    }

    // Crafted TSV / crop / coords inputs.
    let crop_cases = [
        "",
        "0,0,0,0",
        "0.0,0.0,NaN,0.5",
        "0.0,0.0,inf,0.5",
        "-inf,0,1,1",
        "0.5,0.5,0.6,0.6",
        "1,2,3",
        "a,b,c,d",
    ];
    for c in crop_cases {
        let _ = NormCrop::parse(c);
    }
    for (x, y) in [
        (f64::NAN, 0.5),
        (f64::INFINITY, 0.5),
        (f64::NEG_INFINITY, 0.5),
        (-1.0, 2.0),
        (0.0, 1.0),
    ] {
        let _ = normalized_to_hid(x, y);
    }

    let tsv_cases = [
        "",
        "header\n5\t1\t1\t1\t1\t1\t4294967295\t4294967295\t10\t10\t99.0\tmax\n",
        "h\n5\t0\t0\t0\t0\t0\t0\t0\t0\t0\tNaN\tword\n",
        "h\n5\t\t\t\t\t\t\t\t\t\t\t\n",
    ];
    for tsv in tsv_cases {
        let _ = parse_tesseract_tsv(tsv, "max word", 100, 100, None);
    }

    // Crafted truncated JPEG/PNG inputs.
    let img_cases: &[&[u8]] = &[b"", b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n", b"garbage"];
    let valid_crop = NormCrop {
        rx: 0.0,
        ry: 0.0,
        rw: 0.5,
        rh: 0.5,
    };
    for data in img_cases {
        let _ = frame_diff_pct(data, data);
        let _ = render_grid_overlay(data);
        let _ = encode_inline_jpeg(data, 64);
        let _ = crop_to_png(data, valid_crop);
    }

    // Deterministic xorshift64 fuzz smoke across 200 mutated blobs.
    let mut rng = XorShift64(0x9E37_79B9_7F4A_7C15);
    for _ in 0..200 {
        let blob = rng.next_bytes(256);
        let mut reader = BufReader::new(&blob[..]);
        let _ = serve_io(&cfg, &mut reader, &mut io::sink());

        let text = String::from_utf8_lossy(&blob);
        if let Ok(parsed) = toml::from_str::<FleetConfig>(&text) {
            let _ = parsed.validate();
        }
        let _ = NormCrop::parse(&text);
        let _ = parse_tesseract_tsv(&text, "a b", 1920, 1080, None);
        let _ = frame_diff_pct(&blob, &blob);
        let _ = render_grid_overlay(&blob);
        let _ = encode_inline_jpeg(&blob, 32);
        let _ = crop_to_png(&blob, valid_crop);
    }
}
