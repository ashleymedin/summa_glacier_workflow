#!/bin/bash
# Slate forcing to 2026-07 once the NCAR gap months are in (slate_gaps): remap, Bettles' wet days, then slate_stream_org_pfwd rebuilt on it
# (cases.yaml last_month 2026-07). Its topology.nc is kept: the rebuild would add the fitted man_n, a separate change. Touches ready when done.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH; S=scratch/2026-12-04/slate_extend; F=data/domain_SlateCreek/forcing
rm -f $S/ready
until grep -q '^done' scratch/2026-12-04/slate_gaps/run.log 2>/dev/null; do sleep 300; done
caffeinate -ims -w $$ & disown
step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $S/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
[ $(ls $F/raw_data_ncar/*_2026{03,04}.nc 2>/dev/null | wc -l) -eq 2 ] || { echo "2026-03/04 missing"; exit 1; }
cp $F/SUMMA_input/SlateCreek_ERA5_remapped_domain_SlateCreek_ERA5_merged_200610.nc $S/old_200610.nc
step remap python remap_forcing.py domains/slate_creek.yaml
step check_old python -I -c "
import xarray as xr, numpy as np, sys
a=xr.open_dataset('$S/old_200610.nc'); b=xr.open_dataset('$F/SUMMA_input/SlateCreek_ERA5_remapped_domain_SlateCreek_ERA5_merged_200610.nc')
d=[v for v in a.data_vars if np.issubdtype(a[v].dtype,np.number) and not np.allclose(a[v].values,b[v].values,equal_nan=True)]
print('differ:',d); sys.exit(1 if d else 0)"
step wet_days python wet_day_correction.py $F/SUMMA_input data/domain_SlateCreek/observations/stations/193:bettles $F/SUMMA_input/wet_days_bettles --fit-years 2006 2011
n=$(ls $F/SUMMA_input/wet_days_bettles/*.nc | wc -l); [ $n -ge 262 ] || { echo "wet_days_bettles has $n months"; exit 1; }
B=runs/slate_stream_org_pfwd; mkdir -p $S/before; cp -R $B/summa_inputs $B/topology.nc $S/before/
step build python build_cases.py cases.yaml slate_stream_org_pfwd
cp $S/before/topology.nc $B/topology.nc
step diff bash -c "diff -rq $S/before/summa_inputs $B/summa_inputs | grep -v -E 'forcingFileList' ; true"
echo "forcing files: $(wc -l < $B/summa_inputs/forcingFileList.txt)"
touch $S/ready; echo "ready $(date)"
