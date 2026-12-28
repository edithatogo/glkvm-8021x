# Root is required inside this ephemeral CI container to create veth/netns and run hostapd/wpa_supplicant.
# trivy:ignore:AVD-DS-0002
# trivy:ignore:DS-0002
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      freeradius hostapd wpasupplicant iproute2 openssl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY run_8021x_e2e.sh /lab/run_8021x_e2e.sh
RUN chmod 0755 /lab/run_8021x_e2e.sh
ENTRYPOINT ["/lab/run_8021x_e2e.sh"]
