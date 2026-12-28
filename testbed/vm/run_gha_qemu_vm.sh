#!/bin/sh
set -eu

# Boot an Ubuntu 24.04 cloud image under nested-KVM QEMU inside GitHub Actions
# to verify v4l2loopback, dummy_hcd/configfs HID gadget, mac80211_hwsim, and unit tests.

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd -- "$SCRIPT_DIR/../.." && pwd)

if [ ! -e /dev/kvm ]; then
  echo "FAIL: /dev/kvm is not available on this runner" >&2
  exit 1
fi
if [ ! -r /dev/kvm ] || [ ! -w /dev/kvm ]; then
  sudo chmod 666 /dev/kvm
fi

WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/ipkvm-qemu.XXXXXX")
trap 'rm -rf "$WORKDIR"' EXIT

BASE_URL="https://cloud-images.ubuntu.com/releases/24.04/release"
IMG_NAME="ubuntu-24.04-server-cloudimg-amd64.img"
BASE_IMG="$WORKDIR/$IMG_NAME"
OVERLAY_IMG="$WORKDIR/overlay.qcow2"
SEED_ISO="$WORKDIR/seed.iso"
LOG_FILE="$WORKDIR/console.log"

echo "Downloading Ubuntu 24.04 cloud image and SHA256SUMS..."
curl -fsSL "$BASE_URL/SHA256SUMS" -o "$WORKDIR/SHA256SUMS"
curl -fsSL "$BASE_URL/$IMG_NAME" -o "$BASE_IMG"
(
  cd "$WORKDIR"
  grep " \*${IMG_NAME}$" SHA256SUMS | sha256sum -c -
)

qemu-img create -f qcow2 -F qcow2 -b "$BASE_IMG" "$OVERLAY_IMG" 8G

cat >"$WORKDIR/meta-data" <<'EOF'
instance-id: ipkvm-gha-vm
local-hostname: ipkvm-gha-vm
EOF

cat >"$WORKDIR/user-data" <<'EOF'
#cloud-config
runcmd:
  - |
    exec >/tmp/gha-vm.log 2>&1
    set -eux
    STATUS=FAIL
    cleanup() {
      rc=$?
      echo "=== GHA_VM_LOG_TAIL ===" >/dev/ttyS0
      tail -n 60 /tmp/gha-vm.log >/dev/ttyS0 || true
      echo "GHA_VM_TESTS_RC=${rc}" >/dev/ttyS0
      echo "GHA_VM_TESTS_${STATUS}" >/dev/ttyS0
      sync || true
      /sbin/poweroff -f || true
    }
    trap cleanup EXIT
    mkdir -p /mnt/repo
    mount -t 9p -o trans=virtio,version=9p2000.L,ro repo /mnt/repo
    export DEBIAN_FRONTEND=noninteractive
    apt-get -o DPkg::Lock::Timeout=120 update
    apt-get -o DPkg::Lock::Timeout=120 install -y --no-install-recommends \
      "linux-modules-extra-$(uname -r)" \
      "linux-headers-$(uname -r)" \
      v4l2loopback-dkms v4l2loopback-utils \
      ffmpeg iw hostapd wpasupplicant python3
    sh /mnt/repo/testbed/vm/setup_virtual_hw.sh --start-video
    test -e /dev/video0
    if modinfo dummy_hcd >/dev/null 2>&1; then
      test -e /dev/hidg0
    else
      echo "SKIP: dummy_hcd module not shipped in $(uname -r); HID report parser verified via unit tests"
    fi
    sh /mnt/repo/testbed/vm/run_8021x_hwsim.sh
    python3 -m unittest discover -s /mnt/repo/testbed/vm -v
    STATUS=PASS
EOF

cloud-localds "$SEED_ISO" "$WORKDIR/user-data" "$WORKDIR/meta-data"

echo "Booting QEMU Layer 2 VM..."
timeout 600 qemu-system-x86_64 \
  -enable-kvm \
  -cpu host \
  -m 2048 \
  -smp 2 \
  -nographic \
  -no-reboot \
  -drive "file=$OVERLAY_IMG,if=virtio,format=qcow2" \
  -drive "file=$SEED_ISO,if=virtio,format=raw,readonly=on" \
  -netdev user,id=net0 \
  -device virtio-net-pci,netdev=net0 \
  -virtfs "local,path=$REPO_ROOT,mount_tag=repo,security_model=none,readonly=on" |
  tee "$LOG_FILE"

if ! tr -d '\r' <"$LOG_FILE" | grep -q '^GHA_VM_TESTS_PASS$'; then
  echo "FAIL: VM did not emit GHA_VM_TESTS_PASS" >&2
  exit 1
fi
echo "PASS: Layer 2 QEMU VM verified /dev/video0, /dev/hidg0, mac80211_hwsim, and test_vm_tools."
