#!/bin/bash
# The Wolverine tributary pair over the whole record, with the evaporation the water budget needs: full.sh
D=$(cd "$(dirname "$0")" && pwd); X="--extra scalarTotalET --extra scalarGroundSublimation --extra scalarCanopySublimation"
for w in 5 0; do T=full$w $D/run.sh wolverine_stream_trib_w onestage_s43 1048 $w $X & sleep 2; done; wait
