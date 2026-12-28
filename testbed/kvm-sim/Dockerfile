FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a
WORKDIR /app
COPY server.py /app/server.py
USER 65532:65532
ENV KVM_MODE=pikvm KVM_HOST=0.0.0.0 KVM_PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s --retries=5 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"
ENTRYPOINT ["python3", "/app/server.py"]
