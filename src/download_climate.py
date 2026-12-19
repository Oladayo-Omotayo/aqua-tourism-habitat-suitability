"""Download NASA POWER climatology for the two dam locations.

NASA POWER (Prediction Of Worldwide Energy Resources) provides free,
key-less monthly/annual climatologies. We request the 2001-2025
climatology of:
  ALLSKY_SFC_SW_DWN  all-sky surface shortwave downward irradiance
                     (kWh/m^2/day) -- the solar-radiation criterion
  WS2M               wind speed at 2 m (m/s) -- the wind-speed criterion
  PRECTOTCORR        corrected precipitation (mm/day) -- rainfall criterion
  T2M                air temperature at 2 m (deg C) -- context only

Coordinates are the midpoints of the ranges printed in Ajayi et al. (2025)
(see published_data.py). The derived values are cached as a small CSV in
results/ so the rest of the pipeline can run offline; re-running this
script refreshes them. If the API is unreachable and a cache exists, the
cache is used and the failure is reported, never silently replaced with
invented numbers.
"""
import csv
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from published_data import SITES

ROOT = Path(__file__).resolve().parent.parent
CACHE_CSV = ROOT / "results" / "nasa_power_climatology.csv"
META_JSON = ROOT / "results" / "nasa_power_metadata.json"
PARAMETERS = ["ALLSKY_SFC_SW_DWN", "WS2M", "PRECTOTCORR", "T2M"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "ANN"]


def fetch_site(name, lat, lon):
    url = ("https://power.larc.nasa.gov/api/temporal/climatology/point"
           f"?parameters={','.join(PARAMETERS)}&community=RE"
           f"&longitude={lon:.4f}&latitude={lat:.4f}&format=JSON")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    return url, payload


def main():
    rows, meta = [], {"retrieved_utc": datetime.now(timezone.utc).isoformat(),
                      "sites": {}}
    try:
        for name, s in SITES.items():
            url, payload = fetch_site(name, s["latitude"], s["longitude"])
            params = payload["properties"]["parameter"]
            meta["sites"][name] = {
                "latitude": s["latitude"], "longitude": s["longitude"],
                "request_url": url,
                "api_header": payload.get("header", {}),
            }
            for param in PARAMETERS:
                for month in MONTHS:
                    rows.append({"site": name, "parameter": param,
                                 "month": month,
                                 "value": params[param][month]})
            print(f"{name}: annual solar={params['ALLSKY_SFC_SW_DWN']['ANN']} "
                  f"kWh/m2/day, wind={params['WS2M']['ANN']} m/s, "
                  f"rain={params['PRECTOTCORR']['ANN']} mm/day, "
                  f"T2M={params['T2M']['ANN']} C")
    except Exception as exc:  # network/API failure: fall back to cache
        if CACHE_CSV.exists():
            print(f"WARNING: NASA POWER download failed ({exc!r}); "
                  f"using cached {CACHE_CSV.name}.")
            return
        raise SystemExit(
            f"NASA POWER download failed ({exc!r}) and no cache exists at "
            f"{CACHE_CSV}. Check the network connection and re-run.")

    CACHE_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_CSV, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["site", "parameter",
                                                "month", "value"])
        writer.writeheader()
        writer.writerows(rows)
    META_JSON.write_text(json.dumps(meta, indent=2))
    print(f"Wrote {CACHE_CSV} ({len(rows)} rows) and {META_JSON}")


if __name__ == "__main__":
    main()
