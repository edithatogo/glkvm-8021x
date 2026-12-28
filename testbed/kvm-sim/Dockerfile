FROM python:3.12-slim
WORKDIR /app
COPY server.py /app/server.py
ENV KVM_MODE=pikvm KVM_HOST=0.0.0.0 KVM_PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s --retries=5 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"
ENTRYPOINT ["python3", "/app/server.py"]
