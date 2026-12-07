#!/usr/bin/env bash
# verifier_fichier.sh — Validate that exactly one readable regular file is provided.
# Exit codes:
#   0 -> PASS (regular file exists and is readable)
#   1 -> FAIL (file missing or not readable)
#   2 -> ERROR (invalid argument count)
set -u

if [ "$#" -ne 1 ]; then
  echo "ERROR: expected exactly 1 file path argument" >&2
  exit 2
fi

if [ ! -f "$1" ]; then
  echo "FAIL: file not found or not a regular file: $1"
  exit 1
fi

if [ ! -r "$1" ]; then
  echo "FAIL: file is not readable: $1"
  exit 1
fi

echo "PASS: readable file: $1"
exit 0
