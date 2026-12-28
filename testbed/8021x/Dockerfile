# Root is required inside this ephemeral CI container to create veth/netns and run hostapd/wpa_supplicant.
# trivy:ignore:AVD-DS-0002
# trivy:ignore:DS-0002
FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      freeradius hostapd wpasupplicant iproute2 openssl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY run_8021x_e2e.sh /lab/run_8021x_e2e.sh
RUN chmod 0755 /lab/run_8021x_e2e.sh
ENTRYPOINT ["/lab/run_8021x_e2e.sh"]
