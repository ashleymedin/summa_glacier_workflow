#!/bin/bash
# Copies the workflow code and round 17's case inputs, observations and SUMMA forcing to /anvil/scratch/x-avanb/gw17, apart from the older copy, and points forcing_path.txt there.
# Do not rerun while a round 17 job is running there.
G=$(cd "$(dirname "$0")/../../../.." && pwd); R=/anvil/scratch/x-avanb/gw17; H=anv
cd "$G"; ssh -o BatchMode=yes -q $H "mkdir -p $R/anvil/logs"
rsync -a --relative ./*.py ./*.yaml runs/*.py "$H:$R/" || exit 1
for c in wolverine_delta_trib wolverine_general_trib gulkana_stream gulkana_general_stream lemon_grus_snow lemon_general_grus lemon_stream_trib lemon_general_trib; do
  rsync -a --relative --copy-links --exclude logs $(ls -d runs/$c/{summa_inputs,forcing,forcing_path.txt,mizuroute.param,topology.nc} 2>/dev/null) "$H:$R/" || exit 1
done
rsync -a --relative --exclude "raw_*" --exclude "*bak" --exclude logs --exclude ".DS_Store" data/domain_{Wolverine,Gulkana,LemonCreek}/observations/calibration "$H:$R/" || exit 1
for d in $(cat runs/{gulkana_stream,gulkana_general_stream,lemon_grus_snow,lemon_general_grus}/forcing_path.txt 2>/dev/null | sort -u); do rsync -a --relative "./${d#$G/}" "$H:$R/" || exit 1; done
rsync -a scratch/2026-12-24/r17/anvil/ "$H:$R/anvil/" || exit 1
ssh -o BatchMode=yes -q $H "cd $R && sed -i 's#$G#$R#' runs/*/forcing_path.txt; grep -rl '$G' runs/*/summa_inputs runs/*/mizuroute.param *.yaml 2>/dev/null; cat runs/*/forcing_path.txt; du -sh ."
