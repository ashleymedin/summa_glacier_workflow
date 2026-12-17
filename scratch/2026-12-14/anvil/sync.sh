#!/bin/bash
# Copies the workflow code, the glacier/stream cases' inputs (no outputs), observations and SUMMA forcing to Anvil scratch, then points forcing_path.txt there.
# Rerun after changing inputs locally; calibration results come back with fetch.sh.
G=$(cd "$(dirname "$0")/../../.." && pwd); R=/anvil/scratch/x-avanb/summa_glacier_workflow; H=anv
CASES="wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general lemon_grus_snow lemon_general_grus slate_added slate_general slate_added_stream slate_general_stream
wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream lemon_stream_grus lemon_general_stream
slate_added_valley slate_general_valley slate_added_stream_valley slate_general_stream_valley"
cd "$G"
rsync -a --relative ./*.py ./*.yaml runs/*.py "$H:$R/"
for c in $CASES; do
  rsync -a --relative --exclude "logs" $(ls -d runs/$c/{summa_inputs,spinup,forcing,forcing_path.txt,mizuroute.param,topology.nc} 2>/dev/null) "$H:$R/"
done
rsync -a --relative --exclude "raw_*" --exclude "*bak" --exclude "logs" --exclude ".DS_Store" \
  data/domain_{Wolverine,Wolverine_general,Gulkana,Gulkana_general,LemonCreek,LemonCreek_grus,LemonCreek_general_grus,SlateCreek,SlateCreekValley}/{observations,forcing/SUMMA_input} "$H:$R/"
ssh -o BatchMode=yes $H "cd $R/runs && for f in */forcing_path.txt; do sed -i 's#$G#$R#' \$f; done; cat */forcing_path.txt | sort -u"
