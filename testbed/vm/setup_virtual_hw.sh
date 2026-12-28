#!/bin/sh
set -eu

# Load virtual V4L2, USB gadget (dummy_hcd + libcomposite), and Wi-Fi (mac80211_hwsim) modules.
modprobe v4l2loopback devices=1 video_nr=0 card_label="ipkvm-sim" exclusive_caps=1 || true
modprobe mac80211_hwsim radios=2 || true
modprobe dummy_hcd || true
modprobe libcomposite || true

setup_usb_gadget() {
  if [ -d /sys/kernel/config ] && command -v mountpoint >/dev/null 2>&1; then
    mountpoint -q /sys/kernel/config || mount -t configfs none /sys/kernel/config 2>/dev/null || true
  fi
  _gdir=/sys/kernel/config/usb_gadget/ipkvm_sim
  [ -d /sys/kernel/config/usb_gadget ] || return 0
  [ -d /sys/class/udc ] || return 0
  _udc=$(ls /sys/class/udc 2>/dev/null | head -n 1 || true)
  [ -n "$_udc" ] || return 0
  [ -d "$_gdir" ] && return 0

  mkdir -p "$_gdir/strings/0x409" "$_gdir/configs/c.1/strings/0x409"
  echo 0x1d6b >"$_gdir/idVendor"
  echo 0x0104 >"$_gdir/idProduct"
  echo "ipkvm-sim" >"$_gdir/strings/0x409/product"
  echo "glkvm-8021x" >"$_gdir/strings/0x409/manufacturer"
  echo "Config 1" >"$_gdir/configs/c.1/strings/0x409/configuration"

  mkdir -p "$_gdir/functions/hid.usb0"
  echo 1 >"$_gdir/functions/hid.usb0/protocol"
  echo 1 >"$_gdir/functions/hid.usb0/subclass"
  echo 8 >"$_gdir/functions/hid.usb0/report_length"
  # Standard 63-byte USB HID boot keyboard report descriptor (required before binding UDC).
  printf '\005\001\011\006\241\001\005\007\031\340\051\347\025\000\045\001\165\001\225\010\201\002\225\001\165\010\201\003\225\005\165\001\005\010\031\001\051\005\221\002\225\001\165\003\221\003\225\006\165\010\025\000\045\145\005\007\031\000\051\145\201\000\300' >"$_gdir/functions/hid.usb0/report_desc"
  ln -s "$_gdir/functions/hid.usb0" "$_gdir/configs/c.1/" 2>/dev/null || true

  echo "$_udc" >"$_gdir/UDC" 2>/dev/null || true
}

setup_usb_gadget

start_virtual_video_feed() {
  if [ "${1:-}" = "--start-video" ] && command -v ffmpeg >/dev/null 2>&1 && [ -e /dev/video0 ]; then
    ffmpeg -re -f lavfi -i testsrc2=size=1280x720:rate=15 \
      -f v4l2 -pix_fmt yuv420p /dev/video0 >/tmp/ipkvm-sim-ffmpeg.log 2>&1 &
    echo "Started synthetic ffmpeg feed on /dev/video0 (pid=$!)"
  fi
}

start_virtual_video_feed "${1:-}"

echo "v4l2 nodes:"
ls -l /dev/video* 2>/dev/null || echo "none"
echo "hid gadget nodes:"
ls -l /dev/hidg* 2>/dev/null || echo "none"
echo "wireless interfaces:"
iw dev 2>/dev/null || echo "none"
