FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      freeradius hostapd wpasupplicant iproute2 openssl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY run_8021x_e2e.sh /lab/run_8021x_e2e.sh
RUN chmod 0755 /lab/run_8021x_e2e.sh
ENTRYPOINT ["/lab/run_8021x_e2e.sh"]
