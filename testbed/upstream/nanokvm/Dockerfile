FROM golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac
ARG UPSTREAM_REPO=https://github.com/sipeed/NanoKVM.git
ARG UPSTREAM_SHA=432e8505082d8df0ab6effc385692e67c1bd7d35
LABEL org.opencontainers.image.source="${UPSTREAM_REPO}" \
      org.opencontainers.image.revision="${UPSTREAM_SHA}"
USER 65532:65532
WORKDIR /app
CMD ["go", "version"]
