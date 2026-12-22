#!/bin/bash
# Copies the Salcha valley forcing, observations, cases (after spinup.py), calibrate.py and the job file to Anvil scratch; cases.yaml as it stands here.
G=$(cd "$(dirname "$0")/../.." && pwd); R=/anvil/scratch/x-avanb/summa_glacier_workflow; H=anv
cd "$G" || exit 1
rsync -a --relative cases.yaml runs/calibrate.py "$H:$R/"
rsync -a --relative --exclude "logs" data/domain_SalchaValley/{observations,forcing/SUMMA_input} "$H:$R/"
rsync -a --relative runs/salcha_general_valley/{summa_inputs,forcing_path.txt} "$H:$R/"
rsync -a scratch/2026-12-22/r16_salcha_valley.jobs "$H:$R/anvil/"
ssh -o BatchMode=yes $H "sed -i 's#$G#$R#' $R/runs/salcha_general_valley/forcing_path.txt; cat $R/runs/salcha_general_valley/forcing_path.txt; ls $R/data/domain_SalchaValley/forcing/SUMMA_input | wc -l"
