use ipkvm_rs::config::FleetConfig;
use ipkvm_rs::coords::{normalized_to_hid, pixel_to_hid};
use ipkvm_rs::mcp::{MAX_MCP_FRAME_BYTES, serve_io};
use ipkvm_rs::policy::{check_paste_limit, exit_code_for_error};
use ipkvm_rs::vision::{NormCrop, parse_tesseract_tsv};
use proptest::prelude::*;
use std::io::BufReader;

proptest! {
    #[test]
    fn normalized_to_hid_in_bounds_and_monotonic(
        rx1 in 0.0f64..=1.0,
        rx2 in 0.0f64..=1.0,
        ry in 0.0f64..=1.0,
    ) {
        let (x1, y1) = normalized_to_hid(rx1, ry).unwrap();
        let (x2, y2) = normalized_to_hid(rx2, ry).unwrap();
        prop_assert!((-32768..=32767).contains(&x1));
        prop_assert!((-32768..=32767).contains(&y1));
        prop_assert!((-32768..=32767).contains(&x2));
        prop_assert!((-32768..=32767).contains(&y2));
        if rx1 <= rx2 {
            prop_assert!(x1 <= x2);
        } else {
            prop_assert!(x1 >= x2);
        }
    }

    #[test]
    fn normalized_to_hid_rejects_out_of_range(
        bad in prop_oneof![-1e6f64..-0.0001, 1.0001f64..1e6],
        ok in 0.0f64..=1.0,
    ) {
        prop_assert!(normalized_to_hid(bad, ok).is_err());
        prop_assert!(normalized_to_hid(ok, bad).is_err());
    }

    #[test]
    fn pixel_to_hid_always_valid_for_positive_dims(
        w in 1u32..=8192,
        h in 1u32..=8192,
        px_frac in 0.0f64..=1.0,
        py_frac in 0.0f64..=1.0,
    ) {
        let px = ((px_frac * f64::from(w)).round() as u32).min(w);
        let py = ((py_frac * f64::from(h)).round() as u32).min(h);
        let (x, y) = pixel_to_hid(px, py, w, h).unwrap();
        prop_assert!((-32768..=32767).contains(&x));
        prop_assert!((-32768..=32767).contains(&y));
    }

    #[test]
    fn norm_crop_parse_roundtrip_and_invalid(
        rx in 0.0f64..=0.5,
        ry in 0.0f64..=0.5,
        rw in 0.01f64..=0.5,
        rh in 0.01f64..=0.5,
    ) {
        let valid = format!("{rx:.4},{ry:.4},{rw:.4},{rh:.4}");
        let parsed = NormCrop::parse(&valid).unwrap();
        prop_assert!(parsed.rx >= 0.0 && parsed.ry >= 0.0);
        prop_assert!(parsed.rw > 0.0 && parsed.rh > 0.0);

        let zero_box = format!("{rx:.4},{ry:.4},0.0,0.5");
        prop_assert!(NormCrop::parse(&zero_box).is_err());
        let over_box = format!("{rx:.4},{ry:.4},1.5,0.5");
        prop_assert!(NormCrop::parse(&over_box).is_err());
    }

    #[test]
    fn parse_tesseract_tsv_never_panics_on_extreme_coords(
        left in any::<u32>(),
        top in any::<u32>(),
        width in any::<u32>(),
        height in any::<u32>(),
        img_w in 1u32..=8192,
        img_h in 1u32..=8192,
    ) {
        let tsv = format!(
            "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n\
             5\t1\t1\t1\t1\t1\t{left}\t{top}\t{width}\t{height}\t95.0\tTarget\n"
        );
        let matches = parse_tesseract_tsv(&tsv, "target", img_w, img_h, None);
        for m in matches {
            let (cx, cy) = m.center();
            prop_assert!((0.0..=1.0).contains(&cx));
            prop_assert!((0.0..=1.0).contains(&cy));
        }
    }

    #[test]
    fn check_paste_limit_invariant_and_exit_code(
        text in ".*",
        max_chars in 0usize..=64,
    ) {
        let res = check_paste_limit(&text, max_chars);
        let ok_expected = max_chars == 0 || text.chars().count() <= max_chars;
        prop_assert_eq!(res.is_ok(), ok_expected);
        if let Err(err) = res {
            prop_assert_eq!(exit_code_for_error(&err), 3);
        }
    }

    #[test]
    fn mcp_serve_io_rejects_oversized_content_length(
        extra in 1usize..=100_000_000,
    ) {
        let len = MAX_MCP_FRAME_BYTES + extra;
        let input = format!("Content-Length: {len}\r\n\r\n{{}}");
        let cfg = FleetConfig::default();
        let mut reader = BufReader::new(input.as_bytes());
        let mut out = Vec::new();
        serve_io(&cfg, &mut reader, &mut out).unwrap();
        let text = String::from_utf8(out).unwrap();
        let body = text.split("\r\n\r\n").nth(1).unwrap_or(text.trim());
        let val: serde_json::Value = serde_json::from_str(body).unwrap();
        prop_assert_eq!(val["error"]["code"].as_i64(), Some(-32600));
    }

    #[test]
    fn backend_kind_all_six_parse_and_roundtrip(
        idx in 0usize..6,
    ) {
        let names = ["glkvm", "pikvm", "blikvm", "jetkvm", "nanokvm", "tinypilot"];
        let name = names[idx];
        let toml_cfg = format!(
            "schema_version = 1\n[[devices]]\nid = \"d\"\ndriver = \"{name}\"\nhosts = [\"http://127.0.0.1:8080\"]\n"
        );
        let parsed: FleetConfig = toml::from_str(&toml_cfg).unwrap();
        prop_assert_eq!(parsed.devices[0].driver.as_str(), name);
    }
}
