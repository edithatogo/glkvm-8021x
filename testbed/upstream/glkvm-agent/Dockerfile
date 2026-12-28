FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /opt/agent-plane
COPY testbed/upstream/glkvm-agent/requirements.txt /opt/agent-plane/requirements.txt
RUN pip install --no-cache-dir --require-hashes --no-deps -r /opt/agent-plane/requirements.txt
COPY agent-plane/agent-kvmd.py agent-plane/agent-kvm agent-plane/kvm-mode-ctl agent-plane/test_agent_plane.py agent-plane/test_fuzz_parsers.py /opt/agent-plane/
USER 65532:65532
ENV AGENT_KVM_SKIP_SYS=1 AGENT_KVM_STATE_DIR=/run/agent-kvm
ENTRYPOINT ["sh", "-c", "python3 -c 'import aiohttp, PIL' && python3 -m unittest discover -s /opt/agent-plane -v"]
