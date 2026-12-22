"""One day of the levels from AWS against the month on disk (Salcha, 1 March 2025, from the CDS)."""
import os, sys, time
import numpy as np, xarray as xr
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path.insert(0, HERE)
import acquire_era5_levels as L
if __name__ == "__main__":
    ref = xr.open_dataset(os.path.join(HERE, "data/domain_Salcha/forcing/raw_levels/domain_Salcha_ERA5_levels_202503.nc")).isel(time=slice(0, 8))
    lat, lon = ref.latitude.values, ref.longitude.values
    rows, cols = L.box([lat.max(), lon.min(), lat.min(), lon.max()])
    for k, name, f in (("t", "airtemp", 1.0), ("q", "spechum", 1.0), ("z", "height", 1 / L.G)):
        t = time.time(); v = L.ncar_day((2025, 3, 1, k, list(ref.level.values), rows, cols, L.AWS)) * f
        r = ref[name].sortby("level").sortby("latitude", ascending=False).sortby("longitude").values
        print(name, v.shape, r.shape, f"range {r.min():.4g}..{r.max():.4g}, largest difference {np.abs(v - r).max():.3g}, {time.time()-t:.0f} s", flush=True)
