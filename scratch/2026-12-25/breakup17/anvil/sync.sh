#!/bin/bash
# Copies the workflow code and the cases named (inputs, observations, SUMMA forcing) to /anvil/scratch/x-avanb/gw_breakup, apart from the other copies: sync.sh CASE...
# Do not rerun on a case with a job running there.
G=$(cd "$(dirname "$0")/../../../.." && pwd); R=/anvil/scratch/x-avanb/gw_breakup; H=anv
cd "$G"; ssh -o BatchMode=yes -q $H "mkdir -p $R/anvil/logs"
rsync -a --relative ./*.py ./*.yaml domains/*.yaml runs/*.py "$H:$R/" || exit 1
for c in "$@"; do
  rsync -a --relative --exclude logs runs/$c/{summa_inputs,forcing_path.txt} "$H:$R/" || exit 1
  f=$(cat runs/$c/forcing_path.txt); f=${f#$G/}; d=${f%%/forcing/*}
  rsync -a --relative "./$f"*.* "$H:$R/" || exit 1
  rsync -a --relative --exclude .DS_Store "$d/observations/calibration" "$H:$R/" || exit 1
done
rsync -a "$G/scratch/2026-12-25/breakup17/anvil/" "$H:$R/anvil/" || exit 1
ssh -o BatchMode=yes -q $H "cd $R && sed -i 's#$G#$R#' runs/*/forcing_path.txt; grep -rlI '$G' runs/*/summa_inputs 2>/dev/null; cat runs/*/forcing_path.txt; du -sh ."
