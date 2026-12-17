#!/bin/zsh
# Salcha and Matanuska on valley floor / upland / alpine HRUs: their HRU steps and permafrost/organic soil on copies of their domains
cd ${0:a:h}/../../..
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
for y in salcha matanuska; do
  D=data/domain_$( [ $y = salcha ] && echo Salcha || echo Matanuska )Valley
  python setup_glacier_domain.py domains/${y}_valley.yaml --steps bands upland hrus vegetation zonal && python acquire_permafrost.py $D && python acquire_soil_organic.py $D && echo "$y DONE"
done
