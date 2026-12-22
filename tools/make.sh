#!/usr/bin/env bash
# Render every variant (4 at a time), cut the bitmaps, check and pack. Usage: tools/make.sh <work dir>
set -e
mkdir -p "$1"; n=0
for v in base:0 base:1 base:2 base:3 base:4 base:5 base:6 base:7 hover:0 down:0 on:0 one:0 thumb:0 thumbdown:0; do
  PART=${v%:*} FRAME=${v#*:} python tools/skin_v3.py "$1" & n=$((n+1)); [ $((n%4)) = 0 ] && wait
done; wait
python tools/cut.py "$1"; python tools/build.py
