use anyhow::{Context, Result, anyhow};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use image::codecs::jpeg::JpegEncoder;
use image::imageops::FilterType;
use image::{DynamicImage, GenericImageView, ImageFormat, Rgb, RgbImage};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

#[derive(Debug, Clone, Copy)]
pub struct NormCrop {
    pub rx: f64,
    pub ry: f64,
    pub rw: f64,
    pub rh: f64,
}

impl NormCrop {
    pub fn parse(spec: &str) -> Result<Self> {
        let parts: Vec<f64> = spec
            .split(',')
            .map(|p| p.trim().parse::<f64>())
            .collect::<std::result::Result<Vec<_>, _>>()
            .with_context(|| format!("invalid crop spec '{spec}', expected rx,ry,rw,rh"))?;
        if parts.len() != 4 {
            return Err(anyhow!("crop spec must have 4 numbers: rx,ry,rw,rh"));
        }
        let c = Self {
            rx: parts[0],
            ry: parts[1],
            rw: parts[2],
            rh: parts[3],
        };
        if !c.rx.is_finite()
            || !c.ry.is_finite()
            || !c.rw.is_finite()
            || !c.rh.is_finite()
            || !(0.0..=1.0).contains(&c.rx)
            || !(0.0..=1.0).contains(&c.ry)
            || c.rw <= 0.0
            || c.rh <= 0.0
            || c.rx + c.rw > 1.0001
            || c.ry + c.rh > 1.0001
        {
            return Err(anyhow!("crop box out of 0.0..=1.0 bounds: {c:?}"));
        }
        Ok(c)
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TextMatch {
    pub text: String,
    pub rx: f64,
    pub ry: f64,
    pub rw: f64,
    pub rh: f64,
    pub confidence: f64,
}

impl TextMatch {
    pub fn center(&self) -> (f64, f64) {
        (
            (self.rx + self.rw / 2.0).clamp(0.0, 1.0),
            (self.ry + self.rh / 2.0).clamp(0.0, 1.0),
        )
    }
}

#[derive(Debug, Clone)]
pub struct ChangeResult {
    pub changed: bool,
    pub settled: bool,
    pub max_diff_pct: f64,
    pub elapsed_ms: u128,
    pub final_frame: Vec<u8>,
}

pub fn save_screenshot(dir: &Path, device_id: &str, bytes: &[u8], keep: usize) -> Result<PathBuf> {
    let dev_dir = dir.join(device_id);
    fs::create_dir_all(&dev_dir)
        .with_context(|| format!("failed to create screenshot dir {}", dev_dir.display()))?;
    let ts = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_millis());
    let path = dev_dir.join(format!("{ts}.jpg"));
    fs::write(&path, bytes)
        .with_context(|| format!("failed to write screenshot {}", path.display()))?;
    if keep > 0 {
        prune_screenshots(&dev_dir, keep)?;
    }
    Ok(path)
}

pub fn prune_screenshots(dev_dir: &Path, keep: usize) -> Result<()> {
    let mut entries: Vec<_> = fs::read_dir(dev_dir)?
        .filter_map(std::result::Result::ok)
        .map(|e| e.path())
        .filter(|p| p.extension().and_then(|s| s.to_str()) == Some("jpg"))
        .collect();
    if entries.len() <= keep {
        return Ok(());
    }
    entries.sort();
    let to_remove = entries.len() - keep;
    for path in entries.into_iter().take(to_remove) {
        let _ = fs::remove_file(path);
    }
    Ok(())
}

/// Crop encoded JPEG/PNG bytes to normalized bounds and re-encode as PNG for OCR.
pub fn crop_to_png(bytes: &[u8], crop: NormCrop) -> Result<Vec<u8>> {
    let img = image::load_from_memory(bytes).context("failed to decode image")?;
    let (w, h) = (img.width(), img.height());
    let x = ((crop.rx * f64::from(w)).round() as u32).min(w.saturating_sub(1));
    let y = ((crop.ry * f64::from(h)).round() as u32).min(h.saturating_sub(1));
    let cw = ((crop.rw * f64::from(w)).round() as u32)
        .max(1)
        .min(w.saturating_sub(x));
    let ch = ((crop.rh * f64::from(h)).round() as u32)
        .max(1)
        .min(h.saturating_sub(y));
    let cropped = img.crop_imm(x, y, cw, ch);
    let mut out = Vec::new();
    cropped.write_to(&mut std::io::Cursor::new(&mut out), ImageFormat::Png)?;
    Ok(out)
}

/// Percentage of pixels (0.0..=100.0) differing by >12 luminance on a 160x90 thumbnail.
pub fn frame_diff_pct(a: &[u8], b: &[u8]) -> Result<f64> {
    let img_a = image::load_from_memory(a)
        .context("failed to decode frame A")?
        .resize_exact(160, 90, FilterType::Nearest)
        .to_luma8();
    let img_b = image::load_from_memory(b)
        .context("failed to decode frame B")?
        .resize_exact(160, 90, FilterType::Nearest)
        .to_luma8();
    let total = img_a.as_raw().len();
    if total == 0 {
        return Ok(0.0);
    }
    let changed = img_a
        .as_raw()
        .iter()
        .zip(img_b.as_raw().iter())
        .filter(|(pa, pb)| (i16::from(**pa) - i16::from(**pb)).unsigned_abs() > 12)
        .count();
    Ok((changed as f64 / total as f64) * 100.0)
}

/// Per-stage OCR timing breakdown (in milliseconds) for `find-text` latency analysis.
#[derive(Debug, Clone, Copy, serde::Serialize)]
pub struct OcrTimings {
    pub decode_crop_ms: f64,
    pub tesseract_ms: f64,
    pub parse_ms: f64,
}

/// Run local `tesseract` on image bytes (optionally cropped). Returns `None` if `tesseract` is missing.
pub fn local_tesseract_ocr(bytes: &[u8], crop: Option<NormCrop>) -> Result<Option<String>> {
    local_tesseract_ocr_with_bin(bytes, crop, "tesseract")
}

fn local_tesseract_ocr_with_bin(
    bytes: &[u8],
    crop: Option<NormCrop>,
    bin: &str,
) -> Result<Option<String>> {
    let data = if let Some(c) = crop {
        crop_to_png(bytes, c)?
    } else {
        bytes.to_vec()
    };
    let ts = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    let tmp = std::env::temp_dir().join(format!("ipkvm-ocr-{ts}.img"));
    fs::write(&tmp, &data)?;
    let out = Command::new(bin)
        .arg(&tmp)
        .arg("stdout")
        .arg("--psm")
        .arg("6")
        .arg("-c")
        .arg("tessedit_do_invert=0")
        .output();
    let _ = fs::remove_file(&tmp);
    let out = match out {
        Ok(o) => o,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        Err(e) => return Err(anyhow::Error::from(e).context("failed to invoke tesseract")),
    };
    if !out.status.success() {
        return Err(anyhow!(
            "tesseract failed: {}",
            String::from_utf8_lossy(&out.stderr)
        ));
    }
    Ok(Some(String::from_utf8_lossy(&out.stdout).to_string()))
}

struct TsvWord {
    left: u32,
    top: u32,
    width: u32,
    height: u32,
    conf: f64,
    text: String,
}

/// Parse Tesseract TSV output and locate case-insensitive single/multi-word matches.
/// Returns normalized `(0.0..=1.0)` bounding boxes in full-screen coordinates.
pub fn parse_tesseract_tsv(
    tsv: &str,
    needle: &str,
    img_w: u32,
    img_h: u32,
    crop: Option<NormCrop>,
) -> Vec<TextMatch> {
    if img_w == 0 || img_h == 0 || needle.trim().is_empty() {
        return Vec::new();
    }
    let target = needle.trim().to_lowercase();
    let mut lines: BTreeMap<(u32, u32, u32, u32), Vec<TsvWord>> = BTreeMap::new();

    for (idx, line) in tsv.lines().enumerate() {
        if idx == 0 {
            continue;
        }
        let cols: Vec<&str> = line.split('\t').collect();
        if cols.len() < 12 || cols[0] != "5" {
            continue;
        }
        let conf: f64 = cols[10].parse().unwrap_or(-1.0);
        let text = cols[11].trim();
        if conf < 0.0 || text.is_empty() {
            continue;
        }
        let key = (
            cols[1].parse().unwrap_or(0),
            cols[2].parse().unwrap_or(0),
            cols[3].parse().unwrap_or(0),
            cols[4].parse().unwrap_or(0),
        );
        let word = TsvWord {
            left: cols[6].parse().unwrap_or(0),
            top: cols[7].parse().unwrap_or(0),
            width: cols[8].parse().unwrap_or(0),
            height: cols[9].parse().unwrap_or(0),
            conf,
            text: text.to_string(),
        };
        lines.entry(key).or_default().push(word);
    }

    let mut matches = Vec::new();
    let needle_words = target.split_whitespace().count();

    for words in lines.values() {
        if needle_words == 1 {
            for w in words {
                if w.text.to_lowercase().contains(&target) {
                    matches.push(build_match(
                        w.text.clone(),
                        w.left,
                        w.top,
                        w.left.saturating_add(w.width),
                        w.top.saturating_add(w.height),
                        w.conf,
                        img_w,
                        img_h,
                        crop,
                    ));
                }
            }
        } else if words.len() >= needle_words {
            for i in 0..=words.len() - needle_words {
                let slice = &words[i..i + needle_words];
                let phrase = slice
                    .iter()
                    .map(|w| w.text.as_str())
                    .collect::<Vec<_>>()
                    .join(" ");
                if phrase.to_lowercase().contains(&target) {
                    let min_l = slice.iter().map(|w| w.left).min().unwrap_or(0);
                    let min_t = slice.iter().map(|w| w.top).min().unwrap_or(0);
                    let max_r = slice
                        .iter()
                        .map(|w| w.left.saturating_add(w.width))
                        .max()
                        .unwrap_or(0);
                    let max_b = slice
                        .iter()
                        .map(|w| w.top.saturating_add(w.height))
                        .max()
                        .unwrap_or(0);
                    let avg_conf = slice.iter().map(|w| w.conf).sum::<f64>() / slice.len() as f64;
                    matches.push(build_match(
                        phrase, min_l, min_t, max_r, max_b, avg_conf, img_w, img_h, crop,
                    ));
                }
            }
        }
    }
    matches
}

#[allow(clippy::too_many_arguments)]
fn build_match(
    text: String,
    min_l: u32,
    min_t: u32,
    max_r: u32,
    max_b: u32,
    confidence: f64,
    img_w: u32,
    img_h: u32,
    crop: Option<NormCrop>,
) -> TextMatch {
    let lrx = f64::from(min_l) / f64::from(img_w);
    let lry = f64::from(min_t) / f64::from(img_h);
    let lrw = f64::from(max_r.saturating_sub(min_l)) / f64::from(img_w);
    let lrh = f64::from(max_b.saturating_sub(min_t)) / f64::from(img_h);
    let (rx, ry, rw, rh) = if let Some(c) = crop {
        (c.rx + lrx * c.rw, c.ry + lry * c.rh, lrw * c.rw, lrh * c.rh)
    } else {
        (lrx, lry, lrw, lrh)
    };
    TextMatch {
        text,
        rx,
        ry,
        rw,
        rh,
        confidence,
    }
}

/// Locate text on screen with normalized bounding boxes using local Tesseract TSV output.
pub fn find_text_tsv(bytes: &[u8], needle: &str, crop: Option<NormCrop>) -> Result<Vec<TextMatch>> {
    let (matches, _) = find_text_tsv_timed(bytes, needle, crop)?;
    Ok(matches)
}

/// Same as `find_text_tsv`, but avoids double-decoding on crop and returns stage timings.
pub fn find_text_tsv_timed(
    bytes: &[u8],
    needle: &str,
    crop: Option<NormCrop>,
) -> Result<(Vec<TextMatch>, OcrTimings)> {
    find_text_tsv_timed_with_bin(bytes, needle, crop, "tesseract")
}

fn find_text_tsv_timed_with_bin(
    bytes: &[u8],
    needle: &str,
    crop: Option<NormCrop>,
    bin: &str,
) -> Result<(Vec<TextMatch>, OcrTimings)> {
    let t_decode = std::time::Instant::now();
    let (data, w, h) = if let Some(c) = crop {
        let img = image::load_from_memory(bytes).context("failed to decode image for crop")?;
        let (iw, ih) = img.dimensions();
        let x0 = (c.rx * f64::from(iw)).round().clamp(0.0, f64::from(iw)) as u32;
        let y0 = (c.ry * f64::from(ih)).round().clamp(0.0, f64::from(ih)) as u32;
        let cw = (c.rw * f64::from(iw))
            .round()
            .clamp(1.0, f64::from(iw.saturating_sub(x0)).max(1.0)) as u32;
        let ch = (c.rh * f64::from(ih))
            .round()
            .clamp(1.0, f64::from(ih.saturating_sub(y0)).max(1.0)) as u32;
        let cropped = img.crop_imm(x0, y0, cw, ch);
        let mut buf = Vec::new();
        cropped.write_to(&mut std::io::Cursor::new(&mut buf), ImageFormat::Png)?;
        (buf, cw, ch)
    } else {
        let img = image::load_from_memory(bytes).context("failed to decode image for OCR")?;
        let (iw, ih) = img.dimensions();
        (bytes.to_vec(), iw, ih)
    };
    let decode_crop_ms = t_decode.elapsed().as_secs_f64() * 1000.0;

    let ts = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    let tmp = std::env::temp_dir().join(format!("ipkvm-tsv-{ts}.img"));
    fs::write(&tmp, &data)?;
    let t_tess = std::time::Instant::now();
    let out = Command::new(bin)
        .arg(&tmp)
        .arg("stdout")
        .arg("--psm")
        .arg("6")
        .arg("-c")
        .arg("tessedit_do_invert=0")
        .arg("tsv")
        .output();
    let tesseract_ms = t_tess.elapsed().as_secs_f64() * 1000.0;
    let _ = fs::remove_file(&tmp);
    let out = match out {
        Ok(o) => o,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
            return Err(anyhow!(
                "tesseract binary not found on PATH; required for find-text"
            ));
        }
        Err(e) => return Err(anyhow::Error::from(e).context("failed to invoke tesseract tsv")),
    };
    if !out.status.success() {
        return Err(anyhow!(
            "tesseract tsv failed: {}",
            String::from_utf8_lossy(&out.stderr)
        ));
    }
    let t_parse = std::time::Instant::now();
    let tsv = String::from_utf8_lossy(&out.stdout);
    let matches = parse_tesseract_tsv(&tsv, needle, w, h, crop);
    let parse_ms = t_parse.elapsed().as_secs_f64() * 1000.0;
    Ok((
        matches,
        OcrTimings {
            decode_crop_ms,
            tesseract_ms,
            parse_ms,
        },
    ))
}

/// Overlay a subtle 0.1..0.9 normalized coordinate grid onto JPEG/PNG bytes and return JPEG bytes.
pub fn render_grid_overlay(bytes: &[u8]) -> Result<Vec<u8>> {
    let mut rgb: RgbImage = image::load_from_memory(bytes)
        .context("failed to decode image for grid overlay")?
        .to_rgb8();
    let (w, h) = rgb.dimensions();
    let line_color = [0u8, 220u8, 255u8];

    for step in 1..=9 {
        let gx =
            ((f64::from(w) * (f64::from(step) / 10.0)).round() as u32).min(w.saturating_sub(1));
        for y in 0..h {
            blend_pixel(&mut rgb, gx, y, line_color, 0.45);
        }
        let gy =
            ((f64::from(h) * (f64::from(step) / 10.0)).round() as u32).min(h.saturating_sub(1));
        for x in 0..w {
            blend_pixel(&mut rgb, x, gy, line_color, 0.45);
        }
        let label = format!("0.{step}");
        draw_label(&mut rgb, gx.saturating_add(3), 4, &label);
        draw_label(&mut rgb, 4, gy.saturating_add(3), &label);
    }

    let mut out = Vec::new();
    let mut enc = JpegEncoder::new_with_quality(&mut out, 85);
    enc.encode_image(&DynamicImage::ImageRgb8(rgb))?;
    Ok(out)
}

fn blend_pixel(img: &mut RgbImage, x: u32, y: u32, color: [u8; 3], alpha: f32) {
    let p = img.get_pixel_mut(x, y);
    for (dst, src) in p.0.iter_mut().zip(color.iter()) {
        *dst = (f32::from(*dst) * (1.0 - alpha) + f32::from(*src) * alpha).round() as u8;
    }
}

fn draw_label(img: &mut RgbImage, x: u32, y: u32, text: &str) {
    let scale = 2u32;
    let cw = 4 * scale;
    let ch = 6 * scale;
    let total_w = (text.len() as u32) * cw + 2;
    let (w, h) = img.dimensions();
    // Dark background pill for legibility.
    for dy in 0..ch {
        for dx in 0..total_w {
            let px = x + dx;
            let py = y + dy;
            if px < w && py < h {
                img.put_pixel(px, py, Rgb([10, 15, 22]));
            }
        }
    }
    for (ci, ch_val) in text.chars().enumerate() {
        let glyph = glyph_3x5(ch_val);
        for (row, bits) in glyph.iter().enumerate() {
            for col in 0..3 {
                if (bits >> (2 - col)) & 1 == 1 {
                    for sy in 0..scale {
                        for sx in 0..scale {
                            let px = x + 1 + (ci as u32) * cw + (col as u32) * scale + sx;
                            let py = y + 1 + (row as u32) * scale + sy;
                            if px < w && py < h {
                                img.put_pixel(px, py, Rgb([0, 235, 255]));
                            }
                        }
                    }
                }
            }
        }
    }
}

fn glyph_3x5(c: char) -> [u8; 5] {
    match c {
        '0' => [0b111, 0b101, 0b101, 0b101, 0b111],
        '1' => [0b010, 0b110, 0b010, 0b010, 0b111],
        '2' => [0b111, 0b001, 0b111, 0b100, 0b111],
        '3' => [0b111, 0b001, 0b111, 0b001, 0b111],
        '4' => [0b101, 0b101, 0b111, 0b001, 0b001],
        '5' => [0b111, 0b100, 0b111, 0b001, 0b111],
        '6' => [0b111, 0b100, 0b111, 0b101, 0b111],
        '7' => [0b111, 0b001, 0b010, 0b010, 0b010],
        '8' => [0b111, 0b101, 0b111, 0b101, 0b111],
        '9' => [0b111, 0b101, 0b111, 0b001, 0b111],
        '.' => [0b000, 0b000, 0b000, 0b000, 0b010],
        _ => [0b000, 0b000, 0b000, 0b000, 0b000],
    }
}

/// Resize image down to `max_width` (if wider) and encode as base64 JPEG for inline MCP replies.
pub fn encode_inline_jpeg(bytes: &[u8], max_width: u32) -> Result<String> {
    let img = image::load_from_memory(bytes).context("failed to decode image for inline encode")?;
    let resized = if img.width() > max_width {
        let new_h = ((u64::from(img.height()) * u64::from(max_width)) / u64::from(img.width()))
            .max(1) as u32;
        img.resize_exact(max_width, new_h, FilterType::Triangle)
    } else {
        img
    };
    let mut out = Vec::new();
    let mut enc = JpegEncoder::new_with_quality(&mut out, 80);
    enc.encode_image(&resized)?;
    Ok(STANDARD.encode(out))
}

/// Wait until the screen (or optional normalized crop) changes by at least `min_diff_pct`
/// and optionally settles (<0.5% for 2 consecutive ticks).
pub fn wait_for_change<F>(
    baseline: Vec<u8>,
    timeout: Duration,
    interval: Duration,
    min_diff_pct: f64,
    settle: bool,
    crop: Option<NormCrop>,
    mut grab: F,
) -> Result<ChangeResult>
where
    F: FnMut() -> Result<Vec<u8>>,
{
    let start = Instant::now();
    let mut changed = false;
    let mut stable_ticks = 0u32;
    let mut max_diff_pct = 0.0f64;
    let mut prev = baseline.clone();
    let base_cmp = if let Some(c) = crop {
        crop_to_png(&baseline, c)?
    } else {
        baseline.clone()
    };
    let mut prev_cmp = base_cmp.clone();

    loop {
        if start.elapsed() >= timeout {
            break;
        }
        std::thread::sleep(interval);
        let cur = grab()?;
        let cur_cmp = if let Some(c) = crop {
            crop_to_png(&cur, c)?
        } else {
            cur.clone()
        };
        let diff_from_base = frame_diff_pct(&base_cmp, &cur_cmp)?;
        let diff_from_prev = frame_diff_pct(&prev_cmp, &cur_cmp)?;
        if diff_from_base > max_diff_pct {
            max_diff_pct = diff_from_base;
        }
        if !changed && diff_from_base >= min_diff_pct {
            changed = true;
            if !settle {
                return Ok(ChangeResult {
                    changed: true,
                    settled: false,
                    max_diff_pct,
                    elapsed_ms: start.elapsed().as_millis(),
                    final_frame: cur,
                });
            }
        }
        if changed && settle {
            if diff_from_prev < 0.5 {
                stable_ticks += 1;
                if stable_ticks >= 2 {
                    return Ok(ChangeResult {
                        changed: true,
                        settled: true,
                        max_diff_pct,
                        elapsed_ms: start.elapsed().as_millis(),
                        final_frame: cur,
                    });
                }
            } else {
                stable_ticks = 0;
            }
        }
        prev = cur;
        prev_cmp = cur_cmp;
    }

    Ok(ChangeResult {
        changed,
        settled: false,
        max_diff_pct,
        elapsed_ms: start.elapsed().as_millis(),
        final_frame: prev,
    })
}

pub fn wait_until<F>(timeout: Duration, interval: Duration, mut pred: F) -> Result<bool>
where
    F: FnMut() -> Result<bool>,
{
    let start = Instant::now();
    loop {
        if pred()? {
            return Ok(true);
        }
        if start.elapsed() >= timeout {
            return Ok(false);
        }
        std::thread::sleep(interval);
    }
}

#[cfg(all(test, unix))]
#[allow(clippy::unwrap_used)]
mod tests {
    use super::*;
    use std::os::unix::fs::PermissionsExt;

    fn tiny_png() -> Vec<u8> {
        let img = RgbImage::from_pixel(40, 20, image::Rgb([255, 255, 255]));
        let mut buf = Vec::new();
        img.write_to(&mut std::io::Cursor::new(&mut buf), ImageFormat::Png)
            .unwrap();
        buf
    }

    fn write_script(dir: &Path, name: &str, body: &str) -> String {
        let p = dir.join(name);
        fs::write(&p, body).unwrap();
        fs::set_permissions(&p, fs::Permissions::from_mode(0o755)).unwrap();
        p.to_string_lossy().into_owned()
    }

    #[test]
    fn ocr_and_find_text_timed_cover_crop_uncropped_missing_and_error() {
        let dir = std::env::temp_dir().join(format!(
            "ipkvm_vision_test_{}",
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&dir).unwrap();
        let png = tiny_png();

        let fake_tsv = write_script(
            &dir,
            "fake_tsv.sh",
            "#!/bin/sh\nprintf 'level\\tpage_num\\tblock_num\\tpar_num\\tline_num\\tword_num\\tleft\\ttop\\twidth\\theight\\tconf\\ttext\\n'\nprintf '5\\t1\\t1\\t1\\t1\\t1\\t4\\t2\\t10\\t8\\t95\\tReady\\n'\n",
        );
        let fake_ocr = write_script(&dir, "fake_ocr.sh", "#!/bin/sh\nprintf 'Hello\\n'\n");
        let fake_fail = write_script(&dir, "fake_fail.sh", "#!/bin/sh\necho boom >&2\nexit 2\n");

        // Uncropped + cropped TSV timed paths.
        let (m1, t1) = find_text_tsv_timed_with_bin(&png, "Ready", None, &fake_tsv).unwrap();
        assert_eq!(m1.len(), 1);
        assert!(t1.decode_crop_ms >= 0.0 && t1.tesseract_ms >= 0.0 && t1.parse_ms >= 0.0);

        let crop = NormCrop::parse("0.25,0.0,0.5,1.0").unwrap();
        let (m2, t2) = find_text_tsv_timed_with_bin(&png, "Ready", Some(crop), &fake_tsv).unwrap();
        assert_eq!(m2.len(), 1);
        assert!(t2.decode_crop_ms >= 0.0);

        // Missing binary returns Ok(None) for ocr and Err for find-text.
        assert!(
            local_tesseract_ocr_with_bin(&png, None, "definitely-no-such-bin-xyz")
                .unwrap()
                .is_none()
        );
        assert!(
            find_text_tsv_timed_with_bin(&png, "Ready", None, "definitely-no-such-bin-xyz")
                .is_err()
        );

        // Non-zero exit returns Err for both.
        assert!(local_tesseract_ocr_with_bin(&png, None, &fake_fail).is_err());
        assert!(find_text_tsv_timed_with_bin(&png, "Ready", None, &fake_fail).is_err());

        // Successful plain OCR returns stdout.
        let text = local_tesseract_ocr_with_bin(&png, None, &fake_ocr).unwrap();
        assert_eq!(text.as_deref(), Some("Hello\n"));

        let _ = fs::remove_dir_all(&dir);
    }
}
