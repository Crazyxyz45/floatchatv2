import os
import time
import json
import hashlib
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# API key from environment
ARGO_API_KEY = os.getenv("ARGO_API_KEY")

BASE_URL = "https://argovis-api.colorado.edu/argo/profiles"


def _chunk_date_ranges(start_dt: datetime, end_dt: datetime, chunk_days: int = 7):
    cur = start_dt
    while cur <= end_dt:
        chunk_end = min(end_dt, cur + timedelta(days=chunk_days - 1))
        yield cur, chunk_end
        cur = chunk_end + timedelta(days=1)


def _cache_filename(cache_dir: str, start: datetime, end: datetime, bbox, vars_list):
    key = f"{start.isoformat()}_{end.isoformat()}_{bbox}_{vars_list}"
    h = hashlib.md5(key.encode()).hexdigest()
    os.makedirs(cache_dir, exist_ok=True)
    return os.path.join(cache_dir, f"{h}.json")


def fetch_profiles_chunk(api_key: str,
                         start_dt: datetime,
                         end_dt: datetime,
                         bbox,
                         vars_list,
                         retries: int = 3,
                         backoff: int = 2):
    # Argovis expects x-argokey header
    headers = {"x-argokey": api_key} if api_key else {}
    # Build polygon from bbox [lonW, latS, lonE, latN]
    lon_w, lat_s, lon_e, lat_n = bbox
    polygon = [
        [lon_w, lat_s],
        [lon_e, lat_s],
        [lon_e, lat_n],
        [lon_w, lat_n],
        [lon_w, lat_s],
    ]
    params = {
        # Use full-day precision with milliseconds
        "startDate": start_dt.strftime("%Y-%m-%dT00:00:00.000Z"),
        "endDate": end_dt.strftime("%Y-%m-%dT23:59:59.999Z"),
        "polygon": json.dumps(polygon),
    }

    attempt = 0
    while attempt < retries:
        try:
            r = requests.get(BASE_URL, headers=headers, params=params, timeout=60)
            if r.status_code == 200:
                return r.json()
            else:
                attempt += 1
                time.sleep(backoff ** attempt)
        except requests.RequestException:
            attempt += 1
            time.sleep(backoff ** attempt)
    raise RuntimeError(f"Failed to fetch chunk {start_dt} → {end_dt} after {retries} attempts")


def fetch_profiles(api_key: str,
                   start_date,
                   end_date,
                   bbox=[20, -40, 120, 30],
                   vars_list=["TEMP", "PSAL", "PRES"],
                   chunk_days: int = 7,
                   cache_dir: str = "cache") -> pd.DataFrame:
    """
    Returns a pandas DataFrame combining measurements for the requested range.
    - start_date, end_date: 'YYYY-MM-DD' strings or datetime/date objects
    - bbox: [lonW, latS, lonE, latN]
    - vars_list: list of parameter names to request
    - chunk_days: split the request into this many days per chunk to avoid timeouts
    """
    # parse dates
    if isinstance(start_date, str):
        start_dt = datetime.fromisoformat(start_date)
    else:
        start_dt = start_date
    if isinstance(end_date, str):
        end_dt = datetime.fromisoformat(end_date)
    else:
        end_dt = end_date

    all_profiles = []
    for s, e in _chunk_date_ranges(start_dt, end_dt, chunk_days=chunk_days):
        cache_file = _cache_filename(cache_dir, s, e, bbox, vars_list)
        if os.path.exists(cache_file):
            with open(cache_file, "r") as f:
                chunk_json = json.load(f)
        else:
            chunk_json = fetch_profiles_chunk(api_key or ARGO_API_KEY, s, e, bbox, vars_list)
            with open(cache_file, "w") as f:
                json.dump(chunk_json, f)
        # some responses are lists of profile dicts
        if isinstance(chunk_json, list):
            all_profiles.extend(chunk_json)
        elif isinstance(chunk_json, dict) and "data" in chunk_json:
            # defensive: some APIs wrap result in "data"
            all_profiles.extend(chunk_json["data"])
        else:
            # unknown format: try to append as single profile
            all_profiles.append(chunk_json)

    # Flatten: create one row per measurement with profile metadata included
    rows = []
    for prof in all_profiles:
        meta = {
            "profile_id": prof.get("_id") or prof.get("platform_number") or prof.get("wmo"),
            "platform_number": prof.get("platform_number") or prof.get("platform"),
            "timestamp": prof.get("timestamp") or prof.get("date"),
            "lat": prof.get("lat"),
            "lon": prof.get("lon"),
        }
        measurements = prof.get("measurements") or []
        for m in measurements:
            row = {**meta}
            row.update({k.upper(): v for k, v in m.items()})
            rows.append(row)

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)

    # Normalize columns
    rename_map = {}
    for col in df.columns:
        if col.upper() in ("PRES", "P"):
            rename_map[col] = "pres"
        elif col.upper() in ("TEMP", "T"):
            rename_map[col] = "temp"
        elif col.upper() in ("PSAL", "SAL"):
            rename_map[col] = "psal"
    df = df.rename(columns=rename_map)

    for c in ("pres", "temp", "psal"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    return df


if __name__ == "__main__":
    api_key = ARGO_API_KEY
    bbox = [20, -40, 120, 30]
    df = fetch_profiles(api_key, "2022-09-01", "2022-09-30", bbox=bbox, chunk_days=14)
    print("Rows (measurements):", len(df))
    cols = [c for c in ["profile_id", "timestamp", "lat", "lon", "pres", "temp", "psal"] if c in df.columns]
    print(df[cols].head())
    if "temp" in df.columns:
        print(df["temp"].describe())


