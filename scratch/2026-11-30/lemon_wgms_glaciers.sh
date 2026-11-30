#!/bin/bash
# WGMS annual mass-change estimates of Thomas (RGI60-01.01506) and Ptarmigan (RGI60-01.01105) Glaciers, one file each, for cases.yaml's wgms_gru.
cd "$(dirname "$0")/../.."
O=data/domain_LemonCreek/observations/calibration
for g in 01506 01105; do
  /Users/amedin/miniconda3/envs/glacier/bin/python acquire_wgms_amce.py data/external/wgms-amce-2026-02-10 ALA RGI60-01.$g $O/lemoncreek_wgms_amce_$g.nc --first 2005
done
