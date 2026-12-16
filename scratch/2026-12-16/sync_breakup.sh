#!/bin/bash
# Copies the Salcha and Matanuska domains (no raw ERA5, no logs), their YAMLs and cases to Anvil scratch; rerun once forcing and cases exist.
G=$(cd "$(dirname "$0")/../.." && pwd); R=/anvil/scratch/x-avanb/summa_glacier_workflow; H=anv
cd "$G"
rsync -a --relative ./*.py domains/salcha.yaml domains/matanuska.yaml "$H:$R/"
rsync -a --relative --exclude "raw_*" --exclude "logs" --exclude "*bak" --exclude ".DS_Store" --exclude "prev_1gru" \
  data/domain_Salcha data/domain_Matanuska "$H:$R/"
CASES=$(ls -d runs/salcha* runs/matanuska* 2>/dev/null)
for c in $CASES; do
  rsync -a --relative --exclude "logs" $(ls -d $c/{summa_inputs,spinup,forcing,forcing_path.txt,mizuroute.param,topology.nc} 2>/dev/null) "$H:$R/"
done
[ -n "$CASES" ] && ssh -o BatchMode=yes $H "cd $R && for f in $(echo $CASES | sed 's#\([^ ]*\)#\1/forcing_path.txt#g'); do [ -f \$f ] && sed -i 's#$G#$R#' \$f; done"
ssh -o BatchMode=yes $H "du -sh $R/data/domain_Salcha $R/data/domain_Matanuska"
