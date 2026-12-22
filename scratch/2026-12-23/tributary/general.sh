#!/bin/bash
# The general setups' 16t picks on their tributary cases: general.sh
D=$(cd "$(dirname "$0")" && pwd)
T=trib $D/run.sh wolverine_general_trib onestage_16t 1023 - & sleep 2; T=trib $D/run.sh lemon_general_trib onestage_16t 625 - & wait
