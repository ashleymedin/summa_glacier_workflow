#!/bin/bash
# The 16t stream cases with their side channels as a tributary reach under the upland's snow, from the cases of cases.yaml: build.sh
cd "$(dirname "$0")/../../.."; PY=~/miniconda3/envs/glacier/bin/python
W="--gru 1 --length 3603 --fall 757 --surface 9912 --elevation 735 --ref-runoff 2.167e-07 --gauge usgs:15236900 --gauge-seg 1"
L="--gru 3 --length 1351 --fall 582 --surface 12000 --elevation 604 --ref-runoff 1.692e-07 --gauge usgs:15052000 --gauge-seg 3"
$PY add_tributary.py runs/wolverine_stream_delta runs/wolverine_delta_trib $W
$PY add_tributary.py runs/wolverine_general_stream runs/wolverine_general_trib $W
$PY add_tributary.py runs/lemon_stream_grus runs/lemon_stream_trib $L
$PY add_tributary.py runs/lemon_general_stream runs/lemon_general_trib $L
