#!/bin/sh
set -eu

# Load virtual V4L2, USB gadget (dummy_hcd + libcomposite), and Wi-Fi (mac80211_hwsim) modules.
modprobe v4l2loopback devices=1 video_nr=0 card_label="ipkvm-sim" exclusive_caps=1 || true
modprobe mac80211_hwsim radios=2 || true
modprobe dummy_hcd || true
modprobe libcomposite || true

echo "v4l2 nodes:"
ls -l /dev/video* 2>/dev/null || echo "none"
echo "wireless interfaces:"
iw dev 2>/dev/null || echo "none"
