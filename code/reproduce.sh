#!/usr/bin/env bash
# Rebuild both implementations, recompute, compare with archived data.
# Usage: ./reproduce.sh [n]   (default: 17, 18 and 19)
set -euo pipefail
cd "$(dirname "$0")"
g++ -O3 -fopenmp -o zdom1 zdom1.cpp
g++ -O3 -fopenmp -o zdom2 zdom2.cpp
run_n() {
  local n="$1"
  ./zdom1 "$n" "repro1-n${n}.txt"
  ./zdom2 "$n" "repro2-n${n}.txt"
  cmp "repro1-n${n}.txt" "repro2-n${n}.txt"
  echo "n=${n}: implementations byte-identical"
  if [ -f "../data/results1-n${n}.txt.gz" ]; then
    gzip -dc "../data/results1-n${n}.txt.gz" | cmp - "repro1-n${n}.txt"
    echo "n=${n}: implementation 1 matches archived raw data"
  fi
  if [ -f "../data/results2-n${n}.txt.gz" ]; then
    gzip -dc "../data/results2-n${n}.txt.gz" | cmp - "repro2-n${n}.txt"
    echo "n=${n}: implementation 2 matches archived raw data"
  fi
  sha256sum "repro1-n${n}.txt"
}
if [ $# -ge 1 ]; then run_n "$1"; else run_n 17; run_n 18; run_n 19; fi
