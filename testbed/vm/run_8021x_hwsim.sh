#!/bin/sh
set -eu

# Run inside the Layer 2 Lima/QEMU VM after setup_virtual_hw.sh.
command -v iw >/dev/null 2>&1 || {
  echo "MISSING: iw" >&2
  exit 1
}
command -v hostapd >/dev/null 2>&1 || {
  echo "MISSING: hostapd" >&2
  exit 1
}
command -v wpa_supplicant >/dev/null 2>&1 || {
  echo "MISSING: wpa_supplicant" >&2
  exit 1
}
iw dev | grep -q 'Interface ' || {
  echo "No virtual mac80211_hwsim interfaces present" >&2
  exit 1
}
echo "PASS: mac80211_hwsim radios detected; ready for hostapd + FreeRADIUS PEAP/EAP-TLS tests."
