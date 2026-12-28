use anyhow::{Result, anyhow};

/// Convert normalized coordinates (`0.0..=1.0`) to kvmd absolute HID range (`-32768..=32767`).
pub fn normalized_to_hid(rx: f64, ry: f64) -> Result<(i32, i32)> {
    if !rx.is_finite()
        || !ry.is_finite()
        || !(0.0..=1.0).contains(&rx)
        || !(0.0..=1.0).contains(&ry)
    {
        return Err(anyhow!(
            "normalized coordinates out of range 0.0..=1.0: ({rx}, {ry})"
        ));
    }
    let x = (rx * 65535.0 - 32768.0).round().clamp(-32768.0, 32767.0) as i32;
    let y = (ry * 65535.0 - 32768.0).round().clamp(-32768.0, 32767.0) as i32;
    Ok((x, y))
}

/// Convert pixel coordinates to kvmd absolute HID range (`-32768..=32767`).
pub fn pixel_to_hid(px: u32, py: u32, width: u32, height: u32) -> Result<(i32, i32)> {
    if width == 0 || height == 0 {
        return Err(anyhow!("screen dimensions must be non-zero"));
    }
    let rx = (f64::from(px) / f64::from(width)).clamp(0.0, 1.0);
    let ry = (f64::from(py) / f64::from(height)).clamp(0.0, 1.0);
    normalized_to_hid(rx, ry)
}

/// Validate raw HID coordinates are within `-32768..=32767`.
pub fn clamp_hid(x: i32, y: i32) -> (i32, i32) {
    (x.clamp(-32768, 32767), y.clamp(-32768, 32767))
}
