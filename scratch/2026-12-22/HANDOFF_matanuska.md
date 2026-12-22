# Matanuska cases and Salcha's b, night of 22 Dec

- **Glaciers under 1 km2 left out** of `matanuska_valley.yaml` (`min_model_km2: 1`, glacier_extend.py): 41 of 282 kept, 530 of 578 km2 (92%);
  the rest is upland. At most 11 grids in a GRU, was 65. Log: `matanuska_1km2.log`. The band domain `matanuska.yaml` is unchanged.
- **Grid files compressed**, one chunk a grid: attributes + cold state 7.8 GB -> 16 MB with all 282 (every value identical), 7 MB with 41.
- **glacier_k: length** takes each GRU's glaciers from its grids when the YAML lists none.
- Both cases build (28 min, nearly all of it rewriting 262 forcing files once per GRU) and ran WY2005 on one core:
  no-stream 225 s, 0.66 GB; stream 219 s, 0.73 GB. SUMMA not changed. Breakup not tried on Matanuska.
- **Salcha b stays 0.12.** Nine other interior gauges: 0.01-0.25 but Goodpaster 0.45 (`salcha_b/regional_b.py`). No Salcha reach in SWORD v17c, so no SWOT.
  Sentinel-2 (`salcha_b/fit_s2.py`, 41-45 clear days a reach): 0.20 (0.10-0.28) by NDWI > 0, 0.03-0.05 by pixel water share; the method matters more than the data.
- Salcha cases were rebuilt at 23:21 over the 23:05 build while breakup_test.py ran; its "off" run repeats bit for bit.
