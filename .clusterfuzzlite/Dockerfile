FROM gcr.io/oss-fuzz-base/base-builder-rust@sha256:d00c92d66544aff1f020219c68ea9c5fabfd1dce786b4a7fefe1a3672d14ebff
ENV RUSTUP_TOOLCHAIN=nightly-2026-12-28
RUN rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal --component rust-src --no-self-update
COPY . $SRC/glkvm-8021x
WORKDIR $SRC/glkvm-8021x
COPY .clusterfuzzlite/build.sh $SRC/
