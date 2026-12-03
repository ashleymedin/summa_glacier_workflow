#!/bin/bash
# MOD10A1F snow-covered fraction over Slate's three elevation bands (HRUs 1/4/7, 2/5/8, 3/6/9), mid-May to mid-July 2006-2011
cd "$(dirname "$0")/../../.."
D=scratch/2026-12-03/slate_june
caffeinate -ims -w $$ & disown
for b in 1 2 3; do
  ( for y in 2006 2007 2008 2009 2010 2011; do
      ~/miniconda3/envs/glacier/bin/python acquire_modis_snow.py --shapes $D/band$b.shp --start $y-05-10 --end $y-07-20 \
        --utc-offset -9 --workers 2 $D/band${b}_modis_sca.nc
    done ) &
done
wait
