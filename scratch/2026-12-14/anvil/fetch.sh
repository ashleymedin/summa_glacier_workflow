#!/bin/bash
# Copies finished calibrations and their evaluations back from Anvil (no state/ or settings copies); skips names not there yet.
#   ./fetch.sh slate_added_stream r16 r16_s43
#   ./fetch.sh --all        # every case/name in r16_*.jobs and onestage_*.jobs
G=$(cd "$(dirname "$0")/../../.." && pwd); R=/anvil/scratch/x-avanb/summa_glacier_workflow; H=anv
one() {
  for d in "$1/$2" "$1/$2_evaluation"; do
    ssh -o BatchMode=yes -q $H "test -d $R/runs/$d" || { echo "not yet: $d"; continue; }
    mkdir -p "$G/runs/$d" && rsync -a --exclude state --exclude '*_settings' -e "ssh -q" "$H:$R/runs/$d/" "$G/runs/$d/" && echo "fetched $d"
  done
}
if [ "$1" = "--all" ]; then
  grep -h -v '^#' "$(dirname "$0")"/{r16_*,onestage_*}.jobs | awk '{print $3, $4}' | while read c n; do one $c $n; done
else
  c=$1; shift; for n in "$@"; do one $c $n; done
fi
