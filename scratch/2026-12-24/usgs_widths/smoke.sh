#!/bin/bash
# smoke.py on each case given, five at a time: smoke.sh <case> ...
cd "$(dirname "$0")/../../.."; export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH; O=$(mktemp -d /tmp/claude-598/smoke.XXXX)
printf '%s\n' "$@" | xargs -P 5 -I{} python scratch/2026-12-24/usgs_widths/smoke.py {} $O 2>&1
