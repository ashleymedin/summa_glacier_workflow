#!/bin/bash
# Wolverine's tributary under its snow, and Lemon's with and without more rain, over the whole record: all.sh
D=$(cd "$(dirname "$0")" && pwd)
T=full5 $D/run.sh wolverine_stream_trib_w onestage_s43 1048 5 --extra scalarTotalET --extra scalarGroundSublimation --extra scalarCanopySublimation & sleep 2
T=trib $D/run.sh lemon_stream_trib onestage 819 - & sleep 2
T=tribrain $D/run.sh lemon_stream_trib onestage 819 - --pin liquidPrecipMultip=1.86 & wait
