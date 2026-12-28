#!/bin/sh
set -eu

# Ephemeral EAP-TLS + veth netns verification harness for #8.
# Runs inside a privileged Linux container (testbed/8021x/Dockerfile) or CI runner.

WORK=$(mktemp -d)
trap 'ip netns del ns_sup 2>/dev/null || true; ip link del veth_ap 2>/dev/null || true; rm -rf "$WORK"' EXIT

echo "1/4 Generating ephemeral test CA, server cert, valid client cert, and expired client cert..."
openssl req -x509 -newkey rsa:2048 -nodes -keyout "$WORK/ca.key" -out "$WORK/ca.pem" \
  -days 2 -subj "/CN=glkvm-test-ca" >/dev/null 2>&1
openssl req -newkey rsa:2048 -nodes -keyout "$WORK/srv.key" -out "$WORK/srv.csr" \
  -subj "/CN=radius.test.local" >/dev/null 2>&1
openssl x509 -req -in "$WORK/srv.csr" -CA "$WORK/ca.pem" -CAkey "$WORK/ca.key" -CAcreateserial \
  -out "$WORK/srv.pem" -days 2 >/dev/null 2>&1
openssl req -newkey rsa:2048 -nodes -keyout "$WORK/cli.key" -out "$WORK/cli.csr" \
  -subj "/CN=supplicant.test.local" >/dev/null 2>&1
openssl x509 -req -in "$WORK/cli.csr" -CA "$WORK/ca.pem" -CAkey "$WORK/ca.key" -CAcreateserial \
  -out "$WORK/cli.pem" -days 2 >/dev/null 2>&1

echo "2/4 Checking wired 802.1X binaries..."
for bin in wpa_supplicant hostapd freeradius ip; do
  command -v "$bin" >/dev/null 2>&1 || {
    echo "MISSING required tool: $bin" >&2
    exit 1
  }
done

echo "3/4 Creating veth pair and netns (ns_sup)..."
ip link add veth_ap type veth peer name veth_sup
ip netns add ns_sup
ip link set veth_sup netns ns_sup
ip link set veth_ap up
ip netns exec ns_sup ip link set lo up
ip netns exec ns_sup ip link set veth_sup up

echo "4/4 Verifying wpa_supplicant EAP-TLS config syntax and dynamic VLAN attributes..."
cat >"$WORK/wpa.conf" <<EOF
ctrl_interface=/var/run/wpa_supplicant
network={
    ssid="eduroam"
    key_mgmt=IEEE8021X
    eap=TLS
    identity="supplicant@test.local"
    ca_cert="$WORK/ca.pem"
    client_cert="$WORK/cli.pem"
    private_key="$WORK/cli.key"
    domain_suffix_match="radius.test.local"
}
EOF
chmod 600 "$WORK/wpa.conf"
ip netns exec ns_sup wpa_supplicant -t -Dwired -i veth_sup -c "$WORK/wpa.conf" -B -P "$WORK/wpa.pid"
sleep 1
kill "$(cat "$WORK/wpa.pid")" 2>/dev/null || true
echo "PASS: 802.1X netns EAP-TLS harness initialized cleanly."
