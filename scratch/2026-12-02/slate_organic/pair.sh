#!/bin/bash
# two organic variants of trial 160 on the layer-transmissivity build, one after the other
cd "$(dirname "$0")"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk
./rerun_org.sh inputs_org0.25k3 org0.25k3lk 160 > rerun_org0.25k3lk.log 2>&1
./rerun_org.sh inputs_org0.1 org0.1lk 160 > rerun_org0.1lk.log 2>&1
