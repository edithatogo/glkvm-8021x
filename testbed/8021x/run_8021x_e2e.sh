#!/bin/sh
set -eu

# Ephemeral real hostapd + wpa_supplicant EAP-TLS wired 802.1X harness (#8).
# Runs inside a privileged Linux container (testbed/8021x/Dockerfile) or CI runner.
# Tests:
#   1. Valid EAP-TLS + matching domain_suffix_match -> MUST reach COMPLETED.
#   2. Evil-twin / rogue CN (domain_suffix_match mismatch) -> MUST NOT reach COMPLETED.
#   3. Untrusted CA -> MUST NOT reach COMPLETED.

WORK=$(mktemp -d)
HOSTAPD_PID=""
cleanup() {
  [ -n "$HOSTAPD_PID" ] && kill "$HOSTAPD_PID" 2>/dev/null || true
  ip netns exec ns_sup pkill -x wpa_supplicant 2>/dev/null || true
  ip netns del ns_sup 2>/dev/null || true
  ip link del veth_ap 2>/dev/null || true
  rm -rf "$WORK"
}
trap cleanup EXIT

for bin in wpa_supplicant wpa_cli hostapd openssl ip; do
  command -v "$bin" >/dev/null 2>&1 || {
    echo "MISSING required tool: $bin" >&2
    exit 1
  }
done

echo "1/4 Generating ephemeral test CA, server cert (radius.test.local), client cert, and rogue CA..."
cat >"$WORK/srv.ext" <<'EOF'
subjectAltName=DNS:radius.test.local
extendedKeyUsage=serverAuth
EOF
cat >"$WORK/cli.ext" <<'EOF'
extendedKeyUsage=clientAuth
EOF

openssl req -x509 -newkey rsa:2048 -nodes -keyout "$WORK/ca.key" -out "$WORK/ca.pem" \
  -days 2 -subj "/CN=glkvm-test-ca" >/dev/null 2>&1
openssl req -newkey rsa:2048 -nodes -keyout "$WORK/srv.key" -out "$WORK/srv.csr" \
  -subj "/CN=radius.test.local" >/dev/null 2>&1
openssl x509 -req -in "$WORK/srv.csr" -CA "$WORK/ca.pem" -CAkey "$WORK/ca.key" -CAcreateserial \
  -extfile "$WORK/srv.ext" -out "$WORK/srv.pem" -days 2 >/dev/null 2>&1
openssl req -newkey rsa:2048 -nodes -keyout "$WORK/cli.key" -out "$WORK/cli.csr" \
  -subj "/CN=supplicant.test.local" >/dev/null 2>&1
openssl x509 -req -in "$WORK/cli.csr" -CA "$WORK/ca.pem" -CAkey "$WORK/ca.key" -CAcreateserial \
  -extfile "$WORK/cli.ext" -out "$WORK/cli.pem" -days 2 >/dev/null 2>&1
openssl req -x509 -newkey rsa:2048 -nodes -keyout "$WORK/rogue-ca.key" -out "$WORK/rogue-ca.pem" \
  -days 2 -subj "/CN=rogue-evil-twin-ca" >/dev/null 2>&1

echo "2/4 Setting up veth pair + ns_sup and starting wired hostapd EAP server..."
ip link add veth_ap type veth peer name veth_sup
ip netns add ns_sup
ip link set veth_sup netns ns_sup
ip link set veth_ap up
ip netns exec ns_sup ip link set lo up
ip netns exec ns_sup ip link set veth_sup up

cat >"$WORK/hostapd.eap_user" <<'EOF'
* TLS
EOF
cat >"$WORK/hostapd.conf" <<EOF
interface=veth_ap
driver=wired
logger_stdout=-1
logger_stdout_level=2
ieee8021x=1
eap_server=1
eap_user_file=$WORK/hostapd.eap_user
ca_cert=$WORK/ca.pem
server_cert=$WORK/srv.pem
private_key=$WORK/srv.key
use_pae_group_addr=1
EOF

hostapd -B -P "$WORK/hostapd.pid" -f "$WORK/hostapd.log" "$WORK/hostapd.conf"
HOSTAPD_PID=$(cat "$WORK/hostapd.pid")
sleep 1

run_supplicant_case() {
  _name="$1"
  _ca="$2"
  _domain="$3"
  _expect="$4"
  _ctrl="$WORK/ctrl_$_name"
  _pidf="$WORK/wpa_$_name.pid"
  mkdir -p "$_ctrl"
  cat >"$WORK/wpa_$_name.conf" <<EOF
ctrl_interface=$_ctrl
network={
    key_mgmt=IEEE8021X
    eap=TLS
    identity="supplicant@test.local"
    ca_cert="$_ca"
    client_cert="$WORK/cli.pem"
    private_key="$WORK/cli.key"
    domain_suffix_match="$_domain"
}
EOF
  chmod 600 "$WORK/wpa_$_name.conf"
  ip netns exec ns_sup wpa_supplicant -Dwired -i veth_sup -c "$WORK/wpa_$_name.conf" \
    -B -P "$_pidf" -f "$WORK/wpa_$_name.log"
  _st="DISCONNECTED"
  for _i in 1 2 3 4 5 6 7 8 9 10; do
    sleep 1
    _st=$(ip netns exec ns_sup wpa_cli -p "$_ctrl" -i veth_sup status 2>/dev/null | awk -F= '/^wpa_state=/{print $2}' || true)
    [ "$_st" = "COMPLETED" ] && break
  done
  kill "$(cat "$_pidf")" 2>/dev/null || true
  sleep 1
  if [ "$_expect" = "pass" ]; then
    [ "$_st" = "COMPLETED" ] || {
      echo "FAIL [$_name]: expected COMPLETED, got $_st" >&2
      cat "$WORK/wpa_$_name.log" >&2 || true
      exit 1
    }
    echo "PASS [$_name]: EAP-TLS reached COMPLETED"
  else
    [ "$_st" != "COMPLETED" ] || {
      echo "FAIL [$_name]: expected rejection, but reached COMPLETED" >&2
      exit 1
    }
    echo "PASS [$_name]: rejected as expected (state=$_st)"
  fi
}

echo "3/4 Running EAP-TLS positive and adversarial cases..."
run_supplicant_case "valid" "$WORK/ca.pem" "radius.test.local" "pass"
run_supplicant_case "rogue_cn" "$WORK/ca.pem" "expected.corp.example" "reject"
run_supplicant_case "untrusted_ca" "$WORK/rogue-ca.pem" "radius.test.local" "reject"

echo "4/4 PASS: all wired 802.1X EAP-TLS + evil-twin/rogue-CA tests passed."
