#!/bin/bash
# Wolverine added 464 at the top of the new range, rain and upland snow 1.25 (label cap125): cap.sh; run from runs/ with run.sh's environment
caffeinate -ims python rerun_trials.py wolverine_added_10b calibration_r16 464 --pin frozenPrecipMultip@upland=1.25 --pin liquidPrecipMultip=1.25 --label cap125 --ranks 2
