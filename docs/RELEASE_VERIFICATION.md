# Release Verification (Checksums, SBOM & SLSA Provenance)

Every tagged release (`v*`) built by [`.github/workflows/release.yml`](../.github/workflows/release.yml) is gated on `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo-audit`, and `cargo-deny`, and publishes:

- `ipkvm-<tag>-<target>.tar.gz` + `.sha256`
- `ipkvm-<tag>.cdx.json` (deterministic CycloneDX 1.5 SBOM from `ipkvm/Cargo.lock`) + `.sha256`
- `ipkvm-<tag>.f05.json` (F05 v1 release supply-chain contract) + `.sha256`
- Sigstore/GitHub build provenance attestation via `actions/attest-build-provenance`

## 1. Verify SHA-256 Checksum

```sh
shasum -a 256 -c ipkvm-v1.1.0-aarch64-apple-darwin.tar.gz.sha256
shasum -a 256 -c ipkvm-v1.1.0.cdx.json.sha256
shasum -a 256 -c ipkvm-v1.1.0.f05.json.sha256
```

## 2. Verify SLSA / Sigstore Build Provenance

```sh
gh attestation verify ipkvm-v1.1.0-aarch64-apple-darwin.tar.gz \
  --repo edithatogo/glkvm-8021x
gh attestation verify ipkvm-v1.1.0.cdx.json \
  --repo edithatogo/glkvm-8021x
gh attestation verify ipkvm-v1.1.0.f05.json \
  --repo edithatogo/glkvm-8021x
```

## 3. Regenerate & Compare SBOM Locally

```sh
python3 scripts/generate_sbom.py \
  --lock ipkvm/Cargo.lock \
  --name ipkvm-rs \
  --version v1.1.0 \
  --out /tmp/ipkvm-local.cdx.json
diff -u ipkvm-v1.1.0.cdx.json /tmp/ipkvm-local.cdx.json
```

## 4. Signed Release Tags & Reproducible Tarballs

- Linux and macOS release archives are both built by `scripts/deterministic_tar.py` (sorted entries, `uid=0`/`gid=0`, empty `uname`/`gname`, `mtime=$SOURCE_DATE_EPOCH`, gzip `mtime=0`).
- Sign release tags with GPG or SSH before pushing:

```sh
git tag -s v1.0.1 -m "release: v1.0.1"
git tag -v v1.0.1
```

- Repository-standards F05 (`supply-chain-evidence.yml`) runs alongside `build` in `.github/workflows/release.yml` (scanning the `ipkvm/` directory for SPDX SBOM + attestation).
