FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
ARG UPSTREAM_REPO=https://github.com/blikvm/blikvm.git
ARG UPSTREAM_SHA=ea072ce7b0a366410c742e7e3cbd8442346ccf7f
LABEL org.opencontainers.image.source="${UPSTREAM_REPO}" \
      org.opencontainers.image.revision="${UPSTREAM_SHA}"
USER 65532:65532
WORKDIR /app
CMD ["python3", "-c", "import sys; print('Tier 1B blikvm/blikvm blueprint pinned at ${UPSTREAM_SHA}'); sys.exit(0)"]
