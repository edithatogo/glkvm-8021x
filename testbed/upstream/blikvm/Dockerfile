FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
ARG UPSTREAM_REPO_SLUG=blikvm/blikvm-web-server
ARG UPSTREAM_SHA=cecede74ebe75239576c5eebf2eed7c4003a26fa
ARG UPSTREAM_TAR_SHA256=a38369849ee0f7d20f48d74f4e6847e8ed70d53801a97e33e9eeea57c8613521
LABEL org.opencontainers.image.source="https://github.com/${UPSTREAM_REPO_SLUG}" \
      org.opencontainers.image.revision="${UPSTREAM_SHA}"
RUN python3 -c 'import hashlib, os, pathlib, shutil, tarfile, urllib.request; \
slug, sha, expected = os.environ["UPSTREAM_REPO_SLUG"], os.environ["UPSTREAM_SHA"], os.environ["UPSTREAM_TAR_SHA256"]; \
url = f"https://codeload.github.com/{slug}/tar.gz/{sha}"; \
tgz = pathlib.Path("/tmp/upstream.tar.gz"); \
urllib.request.urlretrieve(url, tgz); \
actual = hashlib.sha256(tgz.read_bytes()).hexdigest(); \
assert actual == expected, f"sha256 mismatch: {actual} != {expected}"; \
stage = pathlib.Path("/tmp/upstream-stage"); stage.mkdir(parents=True, exist_ok=True); \
tarfile.open(tgz, "r:gz").extractall(stage, filter="data"); \
top = next(p for p in stage.iterdir() if p.is_dir()); \
shutil.move(str(top), "/upstream"); \
shutil.rmtree(stage); tgz.unlink()' && chmod -R a+rX /upstream
WORKDIR /app
COPY verify_upstream_contracts.py /app/verify_upstream_contracts.py
USER 65532:65532
ENTRYPOINT ["python3", "/app/verify_upstream_contracts.py", "blikvm", "/upstream"]
