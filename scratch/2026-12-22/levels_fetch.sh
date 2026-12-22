#!/bin/sh
# Copy the pressure-level months from Anvil every 30 min until both basins hold Oct 2004 - Sep 2026; months on disk are kept, a lost network is retried.
#   nohup caffeinate -ims scratch/2026-12-22/levels_fetch.sh > scratch/2026-12-22/levels_fetch.log 2>&1 &
cd "$(dirname "$0")/../.." || exit 1
want=264
while :; do
  left=0
  for b in Salcha Matanuska; do
    d=data/domain_$b/forcing/raw_levels
    rsync -a --ignore-existing --timeout=120 -e "ssh -o BatchMode=yes -o ConnectTimeout=30" --include='*_levels_??????.nc' --exclude='*' "anv:/anvil/scratch/x-avanb/era5_aws/$d/" "$d/" 2>&1 | grep -v '^\*\*'
    n=$(ls "$d" | grep -c '_levels_[0-9]*\.nc$')
    echo "$(date '+%m-%d %H:%M') $b $n of $want"
    [ "$n" -ge "$want" ] || left=1
  done
  [ $left = 0 ] && { echo done; exit 0; }
  sleep 1800
done
