# Slate snow conductivity from site data (9 Dec)

- `fetch_958.py` -> `snotel958_daily.csv`: Coldfoot SNOTEL 958 (1070 m) snow depth, SWE, air T, soil T at 2/8/20 in (whole °F).
- `snow_k_snotel.py` -> `snow_k_snotel.out`: k_snow = surface soil flux x depth / (T_soil2in - T_air), 7-day Dec-Mar means,
  depth >= 0.25 m. Soil conductivity ks and capacity C are assumed, so the answer is a range: 0.03-0.09 W/m/K, 0.055 at ks 1.0.
- CF1 = UAF Permafrost Lab "Coldfoot" (US29, 335 m, 62 m borehole): data/external/Coldfoot_CF1. The public files are
  annual deep profiles (24-62 m, -0.7 to -1.1 degC), nothing shallow, so they give permafrost state, not snow k.
- Alaska Permafrost Thaw Database v2.0.0 (Zenodo 17494851): data/external/AK_thaw_database. Location-only attributes;
  the one point near Slate/Coldfoot is that same borehole, plus one slump 35 km away. No thaw depth or conductivity.
