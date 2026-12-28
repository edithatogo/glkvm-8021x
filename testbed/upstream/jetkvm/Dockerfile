FROM golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac
ARG UPSTREAM_REPO=https://github.com/jetkvm/kvm.git
ARG UPSTREAM_SHA=d2d243fe2c07fdb148ef665ff4ed6e732a522f82
LABEL org.opencontainers.image.source="${UPSTREAM_REPO}" \
      org.opencontainers.image.revision="${UPSTREAM_SHA}"
USER 65532:65532
WORKDIR /app
CMD ["go", "version"]
