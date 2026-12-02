#!/bin/bash
# The input and forcing variants the rerun_*.sh scripts read, made from slate_stream_short's (deleted after use; rebuild with this)
cd "$(dirname "$0")"
PY=~/miniconda3/envs/glacier/bin/python; SRC=../../../runs/slate_stream_short
mtable() {  # forest (MODIS class 1) LAI set to $2 in every month of TBL_MPTABLE.TBL in $1
  $PY - "$1/TBL_MPTABLE.TBL" "$2" <<'PY'
import re, sys
p, lai = sys.argv[1], float(sys.argv[2])
lines = open(p).read().split("\n")
i = next(k for k, l in enumerate(lines) if "&noah_mp_modis_parameters" in l)
j = next(k for k in range(i, len(lines)) if re.match(r"\s*LAIM\s*=", lines[k]))
for k in range(j, j + 12):
    lines[k] = re.sub(r"(\d+\.\d+)", f"{lai:.1f}", lines[k], count=1)
open(p, "w").write("\n".join(lines))
PY
}
for L in 1.0 2.0; do rm -rf inputs_lai$L; cp -R $SRC/summa_inputs inputs_lai$L; mtable inputs_lai$L $L; done
rm -rf inputs_smnv; cp -R $SRC/summa_inputs inputs_smnv; sed -i '' 's/^thCondSnow                      jrdn1991/thCondSnow                      smnv2000/' inputs_smnv/modelDecisions.txt
rm -rf inputs_combo; cp -R inputs_lai2.0 inputs_combo; sed -i '' 's/^thCondSnow                      jrdn1991/thCondSnow                      smnv2000/' inputs_combo/modelDecisions.txt
rm -rf inputs_mix; cp -R $SRC/summa_inputs inputs_mix; sed -i '' 's/^thCondSoil                      funcSoilWet/thCondSoil                      mixConstit /' inputs_mix/modelDecisions.txt
$PY snotel_tcorr.py $SRC/forcing forcing_tcorr
$PY snotel_tcorr.py $SRC/forcing forcing_tcorr2 --scale 2
$PY spring_ppt.py $SRC/forcing forcing_sppt0.5 0.5
