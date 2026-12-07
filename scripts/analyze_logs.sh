#!/usr/bin/env bash
# analyze_logs.sh — Count case-insensitive "error" lines across *.log files safely.
set -euo pipefail

LOG_DIR="${1:-logs}"
if [ ! -d "$LOG_DIR" ]; then
  echo "ERROR: directory not found: $LOG_DIR" >&2
  exit 2
fi

shopt -s nullglob
files=("$LOG_DIR"/*.log)
if [ "${#files[@]}" -eq 0 ]; then
  echo "INFO: no .log files found in $LOG_DIR"
  exit 0
fi

for fichier in "${files[@]}"; do
  [ -f "$fichier" ] || continue
  count="$(grep -ic "error" "$fichier" || true)"
  printf "%s: %s error line(s)\n" "$fichier" "$count"
done
