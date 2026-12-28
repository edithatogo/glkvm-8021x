#!/bin/sh
set -eu

# Apply adverse tc/netem profile inside Layer 2 VM (never run on physical host interfaces).
IFACE="${1:-lo}"
DELAY="${2:-40ms}"
JITTER="${3:-15ms}"
LOSS="${4:-2%}"

trap 'tc qdisc del dev "$IFACE" root 2>/dev/null || true' EXIT
tc qdisc replace dev "$IFACE" root netem delay "$DELAY" "$JITTER" loss "$LOSS"
tc qdisc show dev "$IFACE"
echo "PASS: netem profile applied and cleaned up on $IFACE."
