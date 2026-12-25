"""
Step 2: Download Real Historical Uttarakhand Weather & Disaster Datasets.

This script downloads four real, publicly available datasets into
`backend/app/data/raw/` (creating the folder automatically if needed):
1. India Flood Inventory (1967-2023) from Zenodo, filtered for Uttarakhand.
2. NASA Global Landslide Catalog from NASA Open Data, filtered for Uttarakhand.
3. Hourly weather (precipitation, rain, soil moisture) from Open-Meteo Archive API
   for all 13 districts of Uttarakhand (2013-2023).
4. Daily river discharge (m3/s) from Open-Meteo Flood API for all 13 districts (2013-2023).
"""

import io
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

# ---------------------------------------------------------------------------
# 1. File paths & 13 Uttarakhand district coordinates
# ---------------------------------------------------------------------------
# __file__ is backend/training/fetch_uttarakhand_data.py
# .parent.parent takes us up to backend/, then into app/data/raw/
RAW_DIR = Path(__file__).resolve().parent.parent / "app" / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Representative latitude/longitude coordinates for all 13 Uttarakhand districts
UTTARAKHAND_DISTRICTS = {
    "Chamoli": (30.4124, 79.3308),
    "Rudraprayag": (30.2844, 78.9811),
    "Uttarkashi": (30.7268, 78.4354),
    "Tehri Garhwal": (30.3900, 78.4800),
    "Pauri Garhwal": (30.1469, 78.7808),
    "Dehradun": (30.3165, 78.0322),
    "Haridwar": (29.9457, 78.1642),
    "Pithoragarh": (29.5829, 80.2182),
    "Bageshwar": (29.8362, 79.7713),
    "Almora": (29.5892, 79.6467),
    "Champawat": (29.3363, 80.0911),
    "Nainital": (29.3919, 79.4542),
    "Udham Singh Nagar": (28.9875, 79.4141),
}

HTTP_HEADERS = {"User-Agent": "HimaRakshak-EWS/1.0 (Uttarakhand Disaster Research)"}


def read_csv_safely(path: Path) -> pd.DataFrame:
    """Read a CSV file, falling back to latin1 encoding if utf-8 fails."""
    try:
        return pd.read_csv(path, low_memory=False, encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(path, low_memory=False, encoding="latin1")


def request_with_retry(url: str, params: dict | None = None, timeout: int = 60, max_retries: int = 4) -> requests.Response:
    """
    Send an HTTP GET request with polite rate-limit handling.
    If an API returns 429 (Too Many Requests), wait and retry.
    """
    for attempt in range(1, max_retries + 1):
        resp = requests.get(url, params=params, headers=HTTP_HEADERS, timeout=timeout)
        if resp.status_code == 429:
            wait_secs = 5 * attempt
            print(f"    [Rate limit 429] Waiting {wait_secs}s before retry {attempt}/{max_retries}...")
            time.sleep(wait_secs)
            continue
        resp.raise_for_status()
        return resp
    raise RuntimeError(f"Failed after {max_retries} retries for URL: {url}")


# ---------------------------------------------------------------------------
# 2. Dataset 1: India Flood Inventory (1967-2023) via Zenodo API
# ---------------------------------------------------------------------------
def download_india_flood_inventory() -> None:
    print("\n" + "=" * 70)
    print("[1/4] Downloading India Flood Inventory (1967-2023) from Zenodo...")
    print("=" * 70)

    record_url = "https://zenodo.org/api/records/16994648"
    resp = request_with_retry(record_url, timeout=60)
    record_data = resp.json()
    files = record_data.get("files", [])

    if not files:
        raise RuntimeError("No files found in Zenodo record 16994648.")

    downloaded_csvs: list[Path] = []
    for file_info in files:
        fname = file_info.get("key", "zenodo_file")
        download_url = file_info.get("links", {}).get("self")
        if not download_url:
            continue

        print(f"  - Fetching {fname} ({file_info.get('size', 0)} bytes)...")
        f_resp = request_with_retry(download_url, timeout=120)

        if fname.lower().endswith(".zip"):
            # Extract CSV files inside the zip archive into raw/
            with zipfile.ZipFile(io.BytesIO(f_resp.content)) as zf:
                for member in zf.namelist():
                    if member.lower().endswith(".csv") and not member.startswith("__MACOSX"):
                        out_name = Path(member).name
                        out_path = RAW_DIR / out_name
                        out_path.write_bytes(zf.read(member))
                        downloaded_csvs.append(out_path)
                        print(f"    Extracted CSV: {out_path.name}")
        elif fname.lower().endswith(".csv"):
            out_path = RAW_DIR / fname
            out_path.write_bytes(f_resp.content)
            downloaded_csvs.append(out_path)
            print(f"    Saved CSV: {out_path.name}")
        else:
            # Save non-CSV metadata/readme files if any, just for completeness
            out_path = RAW_DIR / fname
            out_path.write_bytes(f_resp.content)
            print(f"    Saved file: {out_path.name}")

    if not downloaded_csvs:
        raise RuntimeError("No CSV files were downloaded or extracted from Zenodo record 16994648.")

    # Filter downloaded CSV(s) for Uttarakhand (also checking older spelling "Uttaranchal")
    uk_frames = []
    for csv_path in downloaded_csvs:
        df = read_csv_safely(csv_path)
        print(f"  - Inspecting {csv_path.name}: {len(df)} total rows, columns = {list(df.columns)}")
        text_cols = df.select_dtypes(include=["object", "string"]).columns
        if len(text_cols) == 0:
            continue
        mask = pd.Series(False, index=df.index)
        for col in text_cols:
            mask |= df[col].astype(str).str.contains(r"uttarakhand|uttaranchal", case=False, na=False)
        filtered = df[mask].copy()
        if not filtered.empty:
            filtered["source_file"] = csv_path.name
            uk_frames.append(filtered)

    if uk_frames:
        uk_floods = pd.concat(uk_frames, ignore_index=True)
    else:
        uk_floods = pd.DataFrame()

    out_uk_path = RAW_DIR / "uttarakhand_floods.csv"
    uk_floods.to_csv(out_uk_path, index=False)
    print(f"\n  [RESULT] Total Uttarakhand flood events found: {len(uk_floods)}")
    print(f"  Saved filtered flood dataset to: {out_uk_path}")

    # Print breakdown by district/location column if present
    if not uk_floods.empty:
        district_cols = [c for c in uk_floods.columns if any(k in c.lower() for k in ("district", "dist", "location", "place", "city", "area"))]
        if district_cols:
            col = district_cols[0]
            print(f"  Breakdown by '{col}' (top 15):")
            print(uk_floods[col].fillna("Unknown").value_counts().head(15).to_string())


# ---------------------------------------------------------------------------
# 3. Dataset 2: NASA Global Landslide Catalog
# ---------------------------------------------------------------------------
def download_nasa_landslides() -> None:
    print("\n" + "=" * 70)
    print("[2/4] Downloading NASA Global Landslide Catalog...")
    print("=" * 70)

    urls = [
        "https://data.nasa.gov/docs/legacy/Global_Landslide_Catalog_Export/Global_Landslide_Catalog_Export_rows.csv",
        "https://data.nasa.gov/api/views/dd9e-wu2v/rows.csv?accessType=DOWNLOAD",
    ]

    raw_path = RAW_DIR / "nasa_landslides.csv"
    downloaded = False
    for idx, url in enumerate(urls, start=1):
        try:
            print(f"  - Trying URL {idx}: {url}")
            resp = request_with_retry(url, timeout=120)
            # Make sure we actually got CSV text and not an HTML error page
            if "text/html" in resp.headers.get("Content-Type", "").lower():
                raise ValueError("Received HTML instead of CSV.")
            raw_path.write_bytes(resp.content)
            downloaded = True
            print(f"    Saved raw NASA catalog ({len(resp.content)} bytes) to: {raw_path.name}")
            break
        except Exception as exc:
            print(f"    [WARN] URL {idx} failed: {exc}")

    if not downloaded:
        raise RuntimeError("Could not download NASA Global Landslide Catalog from primary or fallback URL.")

    df = read_csv_safely(raw_path)
    print(f"  - Total global landslide rows: {len(df)}")

    # Filter for Uttarakhand (case-insensitive across text columns, plus India guard if country column exists)
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    mask = pd.Series(False, index=df.index)
    for col in text_cols:
        mask |= df[col].astype(str).str.contains(r"uttarakhand|uttaranchal", case=False, na=False)

    if "country_name" in df.columns:
        india_mask = df["country_name"].astype(str).str.contains("india", case=False, na=False)
        mask = mask & india_mask

    uk_landslides = df[mask].copy()
    out_uk_path = RAW_DIR / "uttarakhand_landslides.csv"
    uk_landslides.to_csv(out_uk_path, index=False)

    print(f"\n  [RESULT] Total Uttarakhand landslide events found: {len(uk_landslides)}")
    print(f"  Saved filtered landslide dataset to: {out_uk_path}")

    if not uk_landslides.empty:
        for col in ["admin_division_name", "location_description", "landslide_category"]:
            if col in uk_landslides.columns:
                print(f"  Breakdown by '{col}' (top 15):")
                print(uk_landslides[col].fillna("Unknown").value_counts().head(15).to_string())
                break


# ---------------------------------------------------------------------------
# 4. Dataset 3: Open-Meteo Historical Hourly Weather (2013-2023)
# ---------------------------------------------------------------------------
def download_uttarakhand_hourly_weather() -> None:
    print("\n" + "=" * 70)
    print("[3/4] Downloading Open-Meteo Hourly Weather (2013-2023) for 13 Districts...")
    print("=" * 70)

    # Fetch in 2-year chunks from 2013 to 2023 so we capture full continuous
    # monsoon/disaster periods AND normal days without missing-day boundary gaps.
    date_chunks = [
        ("2013-01-01", "2014-12-31"),
        ("2015-01-01", "2016-12-31"),
        ("2017-01-01", "2018-12-31"),
        ("2019-01-01", "2020-12-31"),
        ("2021-01-01", "2022-12-31"),
        ("2023-01-01", "2023-12-31"),
    ]

    archive_url = "https://archive-api.open-meteo.com/v1/archive"
    all_frames: list[pd.DataFrame] = []

    for district, (lat, lon) in UTTARAKHAND_DISTRICTS.items():
        print(f"  - Fetching hourly weather for {district} ({lat}, {lon})...")
        for start_date, end_date in date_chunks:
            params = {
                "latitude": lat,
                "longitude": lon,
                "start_date": start_date,
                "end_date": end_date,
                "hourly": "precipitation,rain,soil_moisture_0_to_7cm",
                "timezone": "Asia/Kolkata",
            }
            resp = request_with_retry(archive_url, params=params, timeout=90)
            hourly = resp.json().get("hourly", {})
            if hourly and "time" in hourly:
                chunk_df = pd.DataFrame({
                    "time": hourly["time"],
                    "district": district,
                    "latitude": lat,
                    "longitude": lon,
                    "precipitation": hourly.get("precipitation"),
                    "rain": hourly.get("rain"),
                    "soil_moisture_0_to_7cm": hourly.get("soil_moisture_0_to_7cm"),
                })
                all_frames.append(chunk_df)

            # Polite pause so Open-Meteo does not rate-limit requests
            time.sleep(0.5)

    weather_df = pd.concat(all_frames, ignore_index=True)
    out_path = RAW_DIR / "uttarakhand_hourly_weather.csv"
    weather_df.to_csv(out_path, index=False)

    print(f"\n  [RESULT] Saved hourly weather to: {out_path}")
    print(f"  Total rows: {len(weather_df)}")
    print(f"  Columns: {list(weather_df.columns)}")
    print("  First 3 rows:")
    print(weather_df.head(3).to_string(index=False))


# ---------------------------------------------------------------------------
# 5. Dataset 4: Open-Meteo Daily River Discharge (2013-2023)
# ---------------------------------------------------------------------------
def download_uttarakhand_river_discharge() -> None:
    print("\n" + "=" * 70)
    print("[4/4] Downloading Open-Meteo Daily River Discharge (2013-2023) for 13 Districts...")
    print("=" * 70)

    flood_url = "https://flood-api.open-meteo.com/v1/flood"
    all_frames: list[pd.DataFrame] = []

    for district, (lat, lon) in UTTARAKHAND_DISTRICTS.items():
        print(f"  - Fetching river discharge for {district} ({lat}, {lon})...")
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": "2013-01-01",
            "end_date": "2023-12-31",
            "daily": "river_discharge",
            "timezone": "Asia/Kolkata",
        }
        resp = request_with_retry(flood_url, params=params, timeout=90)
        daily = resp.json().get("daily", {})
        if daily and "time" in daily:
            dist_df = pd.DataFrame({
                "time": daily["time"],
                "district": district,
                "latitude": lat,
                "longitude": lon,
                "river_discharge": daily.get("river_discharge"),
            })
            all_frames.append(dist_df)

        # Polite pause between API requests
        time.sleep(0.5)

    discharge_df = pd.concat(all_frames, ignore_index=True)
    out_path = RAW_DIR / "uttarakhand_river_discharge.csv"
    discharge_df.to_csv(out_path, index=False)

    print(f"\n  [RESULT] Saved river discharge to: {out_path}")
    print(f"  Total rows: {len(discharge_df)}")
    print(f"  Columns: {list(discharge_df.columns)}")
    print("  First 3 rows:")
    print(discharge_df.head(3).to_string(index=False))


def main() -> None:
    print(f"Raw data directory: {RAW_DIR}")
    download_india_flood_inventory()
    download_nasa_landslides()
    download_uttarakhand_hourly_weather()
    download_uttarakhand_river_discharge()
    print("\nAll 4 Uttarakhand raw datasets downloaded and verified!")


if __name__ == "__main__":
    main()
