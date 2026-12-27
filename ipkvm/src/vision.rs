use anyhow::{anyhow, Context, Result};
use image::imageops::FilterType;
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
        if !(0.0..=1.0).contains(&c.rx)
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

pub fn save_screenshot(dir: &Path, device_id: &str, bytes: &[u8], keep: usize) -> Result<PathBuf> {
    let dev_dir = dir.join(device_id);
    fs::create_dir_all(&dev_dir)
        .with_context(|| format!("failed to create screenshot dir {}", dev_dir.display()))?;
    let ts = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_millis())
        .unwrap_or(0);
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
        .filter_map(|e| e.ok())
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
    let x = ((crop.rx * w as f64).round() as u32).min(w.saturating_sub(1));
    let y = ((crop.ry * h as f64).round() as u32).min(h.saturating_sub(1));
    let cw = ((crop.rw * w as f64).round() as u32)
        .max(1)
        .min(w.saturating_sub(x));
    let ch = ((crop.rh * h as f64).round() as u32)
        .max(1)
        .min(h.saturating_sub(y));
    let cropped = img.crop_imm(x, y, cw, ch);
    let mut out = Vec::new();
    cropped.write_to(&mut std::io::Cursor::new(&mut out), image::ImageFormat::Png)?;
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
        .filter(|(pa, pb)| (**pa as i16 - **pb as i16).unsigned_abs() > 12)
        .count();
    Ok((changed as f64 / total as f64) * 100.0)
}

/// Run local `tesseract` on image bytes (optionally cropped). Returns `None` if `tesseract` is missing.
pub fn local_tesseract_ocr(bytes: &[u8], crop: Option<NormCrop>) -> Result<Option<String>> {
    if Command::new("tesseract").arg("--version").output().is_err() {
        return Ok(None);
    }
    let data = if let Some(c) = crop {
        crop_to_png(bytes, c)?
    } else {
        bytes.to_vec()
    };
    let ts = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = std::env::temp_dir().join(format!("ipkvm-ocr-{ts}.img"));
    fs::write(&tmp, &data)?;
    let out = Command::new("tesseract")
        .arg(&tmp)
        .arg("stdout")
        .arg("--psm")
        .arg("6")
        .output();
    let _ = fs::remove_file(&tmp);
    let out = out.context("failed to invoke tesseract")?;
    if !out.status.success() {
        return Err(anyhow!(
            "tesseract failed: {}",
            String::from_utf8_lossy(&out.stderr)
        ));
    }
    Ok(Some(String::from_utf8_lossy(&out.stdout).to_string()))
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
