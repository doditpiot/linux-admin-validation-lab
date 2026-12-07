#!/usr/bin/env bash
# test_ping.sh — Reproducible timestamped ICMP reachability check (PASS/FAIL).
# Note: an ICMP failure can result from firewall filtering rather than host downtime;
# pair with a TCP/HTTP check (e.g. test_health.py) when validating services.
set -u

TARGET="${1:-192.168.56.101}"
TS="$(date -Is)"

if ping -c 2 -W 2 "$TARGET" > /dev/null 2>&1; then
  printf "%s PASS ping %s\n" "$TS" "$TARGET"
  exit 0
else
  printf "%s FAIL ping %s\n" "$TS" "$TARGET"
  exit 1
fi
