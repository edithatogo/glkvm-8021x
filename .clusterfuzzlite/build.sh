#!/bin/bash -eu
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-$(rustup default | awk '{print $1}')}"
rustup --version
rustc --version --verbose
cargo --version --verbose
export RUSTFLAGS="${RUSTFLAGS:-} -C debug-assertions=on -C overflow-checks=on"
cd "$SRC/glkvm-8021x/ipkvm"
cargo fuzz build -O
for target in fuzz_mcp_io fuzz_tesseract_tsv fuzz_config_toml fuzz_vision_image; do
  cp "fuzz/target/x86_64-unknown-linux-gnu/release/$target" "$OUT/$target"
  cat >"$OUT/$target.options" <<'EOF'
[libfuzzer]
max_len = 16384
timeout = 10
rss_limit_mb = 1024
EOF
  if [ -d "fuzz/corpus/$target" ]; then
    (cd "fuzz/corpus/$target" && zip -q -r "$OUT/${target}_seed_corpus.zip" .)
  fi
done
