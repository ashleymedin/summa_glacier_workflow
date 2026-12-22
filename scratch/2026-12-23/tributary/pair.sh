#!/bin/bash
# The tributary case with the snow cover on and off, calibration years: pair.sh
D=$(cd "$(dirname "$0")" && pwd); for w in 5 0; do $D/run.sh wolverine_stream_trib_w onestage_s43 1048 $w --calibration-years & sleep 2; done; wait
