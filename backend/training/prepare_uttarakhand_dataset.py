"""
Step 3: Real Feature Engineering & Statewide 13-District Metadata.

This script builds real, null-free ML training datasets for all 13 districts of
Uttarakhand using the raw datasets downloaded in Step 2:
1. Fetches real terrain elevation, slope, and curvature for all 13 districts
   from Open-Meteo's free Elevation API and saves:
   - backend/app/data/uttarakhand_districts.json
   - backend/app/data/sample_locations.geojson (preserving existing vil_* routing nodes)
2. Cleans historical flood events (uttarakhand_floods.csv) and Uttarakhand
   landslide events (uttarakhand_landslides.csv, strictly admin_division_name == 'Uttarakhand').
3. Computes district-grouped rolling rainfall, soil moisture, and river stage features
   (using backend/app/services/hydrology_utils.py) with zero bleeding across districts.
4. Labels 2013-2023 disaster windows (1) vs clean monsoon & dry-season baseline hours (0)
   and saves:
   - backend/app/data/real_flood_training.csv
   - backend/app/data/real_landslide_training.csv
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# Ensure `backend/` is importable so we can reuse app.services.hydrology_utils
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.hydrology_utils import discharge_to_river_level_m

DATA_DIR = BACKEND_DIR / "app" / "data"
RAW_DIR = DATA_DIR / "raw"

FLOOD_FEATURES = [
    "rainfall_1h_mm",
    "rainfall_3h_mm",
    "rainfall_6h_mm",
    "rainfall_24h_mm",
    "forecast_precip_next3h_mm",
    "soil_moisture_fraction",
    "river_level_m",
    "river_level_change_1h_m",
    "elevation_m",
    "slope_degrees",
    "distance_to_river_m",
]

LANDSLIDE_FEATURES = [
    "rainfall_1h_mm",
    "rainfall_3h_mm",
    "rainfall_6h_mm",
    "rainfall_24h_mm",
    "antecedent_rainfall_7d_mm",
    "soil_moisture_fraction",
    "slope_angle_degrees",
    "elevation_m",
    "terrain_curvature",
    "historical_landslide_density",
]

# Representative monitoring coordinates and river basin metadata for all 13 districts
DISTRICT_CONFIG = {
    "Chamoli": {
        "lat": 30.4124,
        "lon": 79.3308,
        "river_basin": "Alaknanda",
        "distance_to_river_m": 180.0,
        "hq_population": 21400,
    },
    "Rudraprayag": {
        "lat": 30.2844,
        "lon": 78.9811,
        "river_basin": "Alaknanda / Mandakini",
        "distance_to_river_m": 50.0,
        "hq_population": 9300,
    },
    "Uttarkashi": {
        "lat": 30.7268,
        "lon": 78.4354,
        "river_basin": "Bhagirathi",
        "distance_to_river_m": 120.0,
        "hq_population": 17500,
    },
    "Tehri Garhwal": {
        "lat": 30.3900,
        "lon": 78.4800,
        "river_basin": "Bhagirathi / Bhilangna",
        "distance_to_river_m": 240.0,
        "hq_population": 24000,
    },
    "Pauri Garhwal": {
        "lat": 30.1469,
        "lon": 78.7808,
        "river_basin": "Alaknanda / Nayar",
        "distance_to_river_m": 450.0,
        "hq_population": 25400,
    },
    "Dehradun": {
        "lat": 30.3165,
        "lon": 78.0322,
        "river_basin": "Tons / Song",
        "distance_to_river_m": 320.0,
        "hq_population": 578000,
    },
    "Haridwar": {
        "lat": 29.9457,
        "lon": 78.1642,
        "river_basin": "Ganga",
        "distance_to_river_m": 110.0,
        "hq_population": 228800,
    },
    "Pithoragarh": {
        "lat": 29.5829,
        "lon": 80.2182,
        "river_basin": "Kali / Gori",
        "distance_to_river_m": 380.0,
        "hq_population": 56000,
    },
    "Bageshwar": {
        "lat": 29.8362,
        "lon": 79.7713,
        "river_basin": "Saryu / Gomti",
        "distance_to_river_m": 90.0,
        "hq_population": 9100,
    },
    "Almora": {
        "lat": 29.5892,
        "lon": 79.6467,
        "river_basin": "Kosi / Suyal",
        "distance_to_river_m": 410.0,
        "hq_population": 34100,
    },
    "Champawat": {
        "lat": 29.3363,
        "lon": 80.0911,
        "river_basin": "Kali / Lohawati",
        "distance_to_river_m": 360.0,
        "hq_population": 4800,
    },
    "Nainital": {
        "lat": 29.3919,
        "lon": 79.4542,
        "river_basin": "Kosi / Gaula",
        "distance_to_river_m": 290.0,
        "hq_population": 41400,
    },
    "Udham Singh Nagar": {
        "lat": 28.9875,
        "lon": 79.4141,
        "river_basin": "Sharda / Gaula",
        "distance_to_river_m": 210.0,
        "hq_population": 140900,
    },
}

# Mapping raw flood inventory spellings to canonical 13 Uttarakhand district names
FLOOD_DISTRICT_ALIASES = {
    "chamoli": "Chamoli",
    "rudra prayag": "Rudraprayag",
    "rudraprayag": "Rudraprayag",
    "uttar kashi kashi": "Uttarkashi",
    "uttarkashi": "Uttarkashi",
    "tehri garhwal": "Tehri Garhwal",
    "garhwal": "Pauri Garhwal",
    "pauri garhwal": "Pauri Garhwal",
    "dehradun": "Dehradun",
    "haridwar": "Haridwar",
    "hardwar": "Haridwar",
    "pithoragarh": "Pithoragarh",
    "bageshwar": "Bageshwar",
    "almora": "Almora",
    "champawat": "Champawat",
    "nainital": "Nainital",
    "udam singh nagar": "Udham Singh Nagar",
    "udham singh nagar": "Udham Singh Nagar",
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance (km) between two GPS points."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def nearest_district(lat: float, lon: float) -> str:
    """Find the closest of the 13 Uttarakhand districts for a given lat/lon."""
    best_name = "Chamoli"
    best_dist = float("inf")
    for name, info in DISTRICT_CONFIG.items():
        d = haversine_km(lat, lon, info["lat"], info["lon"])
        if d < best_dist:
            best_dist = d
            best_name = name
    return best_name


# ---------------------------------------------------------------------------
# 1. Fetch Real Elevation, Slope, and Terrain Curvature via Open-Meteo API
# ---------------------------------------------------------------------------
def fetch_district_terrain() -> dict[str, dict]:
    """
    Query Open-Meteo Elevation API for each district center + 4 surrounding points
    (~500m N/S/E/W) to derive real elevation_m, slope_degrees, and terrain_curvature.
    """
    print("\n[1/5] Fetching real DEM elevation & terrain geometry from Open-Meteo...")
    d_lat = 0.0045  # ~500 meters latitude offset

    query_lats: list[float] = []
    query_lons: list[float] = []
    district_names = list(DISTRICT_CONFIG.keys())

    for name in district_names:
        lat = DISTRICT_CONFIG[name]["lat"]
        lon = DISTRICT_CONFIG[name]["lon"]
        d_lon = d_lat / max(math.cos(math.radians(lat)), 0.1)
        # Order per district: center, north, south, east, west
        query_lats.extend([lat, lat + d_lat, lat - d_lat, lat, lat])
        query_lons.extend([lon, lon, lon, lon + d_lon, lon - d_lon])

    url = "https://api.open-meteo.com/v1/elevation"
    params = {
        "latitude": ",".join(f"{x:.5f}" for x in query_lats),
        "longitude": ",".join(f"{x:.5f}" for x in query_lons),
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    elevations = resp.json().get("elevation", [])
    if len(elevations) != len(query_lats):
        raise RuntimeError(f"Expected {len(query_lats)} elevations, got {len(elevations)}")

    terrain: dict[str, dict] = {}
    dist_y_m = d_lat * 111320.0  # ~500.9 m

    for idx, name in enumerate(district_names):
        base = idx * 5
        z_c, z_n, z_s, z_e, z_w = [float(v) for v in elevations[base : base + 5]]
        lat = DISTRICT_CONFIG[name]["lat"]
        d_lon = d_lat / max(math.cos(math.radians(lat)), 0.1)
        dist_x_m = d_lon * 111320.0 * math.cos(math.radians(lat))

        # Finite-difference slope and profile curvature
        dz_dy = (z_n - z_s) / (2.0 * dist_y_m)
        dz_dx = (z_e - z_w) / (2.0 * dist_x_m)
        slope_deg = round(float(np.clip(math.degrees(math.atan(math.hypot(dz_dx, dz_dy))), 0.0, 90.0)), 2)

        d2z_dx2 = (z_e - 2.0 * z_c + z_w) / (dist_x_m ** 2)
        d2z_dy2 = (z_n - 2.0 * z_c + z_s) / (dist_y_m ** 2)
        curvature = round(float(np.clip(-(d2z_dx2 + d2z_dy2) * 100.0, -5.0, 5.0)), 4)

        terrain[name] = {
            "name": name,
            "latitude": lat,
            "longitude": DISTRICT_CONFIG[name]["lon"],
            "elevation_m": round(float(np.clip(z_c, 200.0, 8000.0)), 1),
            "slope_degrees": slope_deg,
            "terrain_curvature": curvature,
            "distance_to_river_m": DISTRICT_CONFIG[name]["distance_to_river_m"],
            "river_basin": DISTRICT_CONFIG[name]["river_basin"],
            "hq_population": DISTRICT_CONFIG[name]["hq_population"],
        }
        print(
            f"  - {name:<18} | elev={terrain[name]['elevation_m']:>6.1f} m | "
            f"slope={slope_deg:>5.2f} deg | curv={curvature:>+7.4f}"
        )

    return terrain


# ---------------------------------------------------------------------------
# 2. Clean Flood & Landslide Event Windows (2013-2023)
# ---------------------------------------------------------------------------
def parse_flood_events() -> tuple[list[tuple[str, pd.Timestamp, pd.Timestamp]], dict[str, int]]:
    """
    Parse India_Flood_Inventory_v3 rows from uttarakhand_floods.csv,
    normalize district names, and return (district, start_ts, end_ts) windows for 2013-2023.
    """
    print("\n[2/5] Parsing and cleaning Uttarakhand flood inventory (2013-2023)...")
    flood_df = pd.read_csv(RAW_DIR / "uttarakhand_floods.csv", low_memory=False)
    flood_df = flood_df[flood_df["source_file"] == "India_Flood_Inventory_v3.csv"].copy()

    # India Flood Inventory uses DD-MM-YYYY HH:MM
    flood_df["start_dt"] = pd.to_datetime(
        flood_df["Start Date"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    missing_start = flood_df["start_dt"].isna()
    if missing_start.any():
        flood_df.loc[missing_start, "start_dt"] = pd.to_datetime(
            flood_df.loc[missing_start, "Start Date"], dayfirst=True, errors="coerce"
        )

    flood_df["end_dt"] = pd.to_datetime(
        flood_df["End Date"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    missing_end = flood_df["end_dt"].isna()
    if missing_end.any():
        flood_df.loc[missing_end, "end_dt"] = pd.to_datetime(
            flood_df.loc[missing_end, "End Date"], dayfirst=True, errors="coerce"
        )

    flood_df["duration_days"] = (
        pd.to_numeric(flood_df["Duration(Days)"], errors="coerce")
        .fillna(1.0)
        .clip(lower=1.0, upper=30.0)
    )

    flood_counts_all_years: dict[str, int] = {d: 0 for d in DISTRICT_CONFIG}
    windows_2013_2023: list[tuple[str, pd.Timestamp, pd.Timestamp]] = []

    for _, row in flood_df.iterrows():
        raw_dists = str(row.get("Districts", ""))
        matched_dists: set[str] = set()
        for token in raw_dists.replace("\n", " ").split(","):
            cleaned = " ".join(token.strip().lower().split())
            if cleaned in FLOOD_DISTRICT_ALIASES:
                matched_dists.add(FLOOD_DISTRICT_ALIASES[cleaned])

        # Fallback: check extent/description text if district said "Parts of Uttar Kashiakhand"
        if not matched_dists:
            combined_text = (
                f"{row.get('Description of Casualties/injured', '')} "
                f"{row.get('Extent of damage ', '')}"
            ).lower()
            for alias, canonical in FLOOD_DISTRICT_ALIASES.items():
                if alias in combined_text:
                    matched_dists.add(canonical)

        for d in matched_dists:
            flood_counts_all_years[d] += 1

        start_dt = row["start_dt"]
        end_dt = row["end_dt"]
        if pd.isna(start_dt) or not matched_dists:
            continue
        if pd.isna(end_dt) or end_dt < start_dt:
            end_dt = start_dt + pd.Timedelta(days=int(round(row["duration_days"])) - 1)
        # Guard against DD-MM vs MM-DD typos (e.g. 08-08-2019 -> 08-09-2019 with Duration=2.0)
        elif (end_dt - start_dt).days > int(round(row["duration_days"])) + 2:
            end_dt = start_dt + pd.Timedelta(days=int(round(row["duration_days"])) - 1)

        if end_dt < pd.Timestamp("2013-01-01") or start_dt > pd.Timestamp("2023-12-31"):
            continue

        # Cover full hours of the event dates: [start_dt 00:00, end_dt 23:00]
        win_start = max(start_dt.normalize(), pd.Timestamp("2013-01-01 00:00:00"))
        win_end = min(end_dt.normalize() + pd.Timedelta(hours=23), pd.Timestamp("2023-12-31 23:00:00"))
        for d in matched_dists:
            windows_2013_2023.append((d, win_start, win_end))

    print(f"  - 2013-2023 district-level flood windows built: {len(windows_2013_2023)}")
    return windows_2013_2023, flood_counts_all_years


def parse_landslide_events() -> tuple[list[tuple[str, pd.Timestamp, pd.Timestamp]], dict[str, int]]:
    """
    Filter NASA Global Landslide Catalog strictly to admin_division_name == 'Uttarakhand',
    map each event's lat/lon to the nearest of the 13 districts, compute historical
    landslide counts/density, and return 2013-2023 event windows.
    """
    print("\n[3/5] Filtering Uttarakhand landslides & mapping to 13 districts...")
    ls_df = pd.read_csv(RAW_DIR / "uttarakhand_landslides.csv", low_memory=False)
    ls_df = ls_df[ls_df["admin_division_name"].astype(str).str.strip() == "Uttarakhand"].copy()

    # NASA GLC uses MM/DD/YYYY hh:mm:ss AM/PM
    ls_df["parsed_date"] = pd.to_datetime(
        ls_df["event_date"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce"
    )
    missing_dt = ls_df["parsed_date"].isna()
    if missing_dt.any():
        ls_df.loc[missing_dt, "parsed_date"] = pd.to_datetime(
            ls_df.loc[missing_dt, "event_date"], errors="coerce"
        )

    landslide_counts: dict[str, int] = {d: 0 for d in DISTRICT_CONFIG}
    windows_2013_2023: list[tuple[str, pd.Timestamp, pd.Timestamp]] = []

    for _, row in ls_df.iterrows():
        lat = pd.to_numeric(row.get("latitude"), errors="coerce")
        lon = pd.to_numeric(row.get("longitude"), errors="coerce")
        if pd.notna(lat) and pd.notna(lon):
            dist_name = nearest_district(float(lat), float(lon))
        else:
            # Fallback to location text matching if coordinates are missing
            loc_text = f"{row.get('location_description', '')} {row.get('event_title', '')}".lower()
            dist_name = "Chamoli"
            for alias, canonical in FLOOD_DISTRICT_ALIASES.items():
                if alias in loc_text:
                    dist_name = canonical
                    break

        landslide_counts[dist_name] += 1

        dt = row["parsed_date"]
        if pd.isna(dt):
            continue
        if dt < pd.Timestamp("2013-01-01") or dt > pd.Timestamp("2023-12-31"):
            continue

        # Mark the 24 hours of the landslide date as the trigger window
        day_start = dt.normalize()
        day_end = day_start + pd.Timedelta(hours=23)
        windows_2013_2023.append((dist_name, day_start, day_end))

    print(f"  - Strict Uttarakhand landslides (all years): {len(ls_df)}")
    print(f"  - 2013-2023 district-level landslide windows: {len(windows_2013_2023)}")
    print(f"  - Counts by district: {landslide_counts}")
    return windows_2013_2023, landslide_counts


# ---------------------------------------------------------------------------
# 3. Save District Metadata & Update sample_locations.geojson
# ---------------------------------------------------------------------------
def save_metadata_and_geojson(
    terrain: dict[str, dict],
    flood_counts: dict[str, int],
    landslide_counts: dict[str, int],
) -> dict[str, dict]:
    """
    Compute normalized historical_landslide_density per district, write
    uttarakhand_districts.json, and update sample_locations.geojson safely
    (keeping all existing vil_* nodes intact for evacuation routing tests).
    """
    max_ls = max(max(landslide_counts.values()), 1)
    for name, info in terrain.items():
        count_ls = landslide_counts.get(name, 0)
        # Scaled smoothly in [0.05, 0.95] based on real historical catalog counts
        density = round(float(np.clip(0.05 + 0.90 * (count_ls / max_ls), 0.0, 1.0)), 4)
        info["historical_landslide_count"] = count_ls
        info["historical_flood_count"] = flood_counts.get(name, 0)
        info["historical_landslide_density"] = density

    districts_out = DATA_DIR / "uttarakhand_districts.json"
    with open(districts_out, "w", encoding="utf-8") as f:
        json.dump(
            {
                "state": "Uttarakhand",
                "total_districts": len(terrain),
                "elevation_source": "Open-Meteo Elevation API (Copernicus DEM)",
                "landslide_source": "NASA Global Landslide Catalog (filtered to Uttarakhand)",
                "flood_source": "India Flood Inventory v3 (1967-2023)",
                "districts": terrain,
            },
            f,
            indent=2,
        )
    print(f"  - Saved 13-district metadata to: {districts_out}")

    # Update sample_locations.geojson while preserving existing vil_* routing nodes
    geojson_path = DATA_DIR / "sample_locations.geojson"
    with open(geojson_path, "r", encoding="utf-8") as f:
        geojson_data = json.load(f)

    existing_features = [
        feat for feat in geojson_data.get("features", [])
        if not str(feat.get("id", "")).startswith("dist_")
    ]

    district_features = []
    for name, info in terrain.items():
        slug = name.lower().replace(" ", "_")
        dist_id = f"dist_{slug}"
        pop = int(info["hq_population"])
        district_features.append(
            {
                "type": "Feature",
                "id": dist_id,
                "geometry": {
                    "type": "Point",
                    "coordinates": [info["longitude"], info["latitude"]],
                },
                "properties": {
                    "id": dist_id,
                    "name": f"{name} District HQ",
                    "district": name,
                    "category": "District Monitoring Station",
                    "elevation_m": info["elevation_m"],
                    "population": pop,
                    "vulnerable_pop": int(round(pop * 0.15)),
                    "river_basin": info["river_basin"],
                    "distance_to_river_m": info["distance_to_river_m"],
                    "slope_degrees": info["slope_degrees"],
                    "terrain_curvature": info["terrain_curvature"],
                    "historical_landslide_density": info["historical_landslide_density"],
                    "primary_shelter_id": "shelter_chamoli_polytechnic",
                    "is_simulated": False,
                },
            }
        )

    geojson_data["metadata"] = {
        "study_region": "Uttarakhand - All 13 Districts (with Chamoli / Alaknanda Routing Corridor)",
        "description": "Chamoli routing settlements plus all 13 Uttarakhand district monitoring stations",
        "is_demonstration_dataset": False,
        "last_updated": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    geojson_data["features"] = existing_features + district_features

    with open(geojson_path, "w", encoding="utf-8") as f:
        json.dump(geojson_data, f, indent=2)
    print(f"  - Updated {geojson_path} ({len(existing_features)} corridor nodes + {len(district_features)} districts)")

    return terrain


# ---------------------------------------------------------------------------
# 4. District-Grouped Rolling Weather & River Feature Engineering
# ---------------------------------------------------------------------------
def build_hourly_feature_table(terrain: dict[str, dict]) -> pd.DataFrame:
    """
    Load hourly weather & daily river discharge, compute rolling features strictly
    grouped per district (`groupby("district")`) so values never bleed across borders.
    """
    print("\n[4/5] Computing district-grouped rolling weather & river features...")
    weather = pd.read_csv(RAW_DIR / "uttarakhand_hourly_weather.csv")
    weather["time"] = pd.to_datetime(weather["time"])
    weather = (
        weather.sort_values(["district", "time"])
        .drop_duplicates(subset=["district", "time"])
        .reset_index(drop=True)
    )

    # Clean any occasional missing hourly sensor values within each district
    g_raw = weather.groupby("district", sort=False)
    weather["precipitation"] = (
        g_raw["precipitation"].ffill().bfill().fillna(0.0).clip(lower=0.0, upper=500.0)
    )
    weather["soil_moisture_fraction"] = (
        g_raw["soil_moisture_0_to_7cm"].ffill().bfill().fillna(0.4).clip(lower=0.0, upper=1.0)
    )

    # Compute rolling rainfall sums strictly per district
    g = weather.groupby("district", sort=False)
    weather["rainfall_1h_mm"] = weather["precipitation"]
    weather["rainfall_3h_mm"] = (
        g["precipitation"].rolling(3, min_periods=1).sum().reset_index(level=0, drop=True).clip(upper=1000.0)
    )
    weather["rainfall_6h_mm"] = (
        g["precipitation"].rolling(6, min_periods=1).sum().reset_index(level=0, drop=True).clip(upper=1500.0)
    )
    weather["rainfall_24h_mm"] = (
        g["precipitation"].rolling(24, min_periods=1).sum().reset_index(level=0, drop=True).clip(upper=2500.0)
    )
    weather["antecedent_rainfall_7d_mm"] = (
        g["precipitation"].rolling(168, min_periods=1).sum().reset_index(level=0, drop=True)
    )

    # Next 3 hours precipitation strictly grouped per district (t+1, t+2, t+3)
    weather["forecast_precip_next3h_mm"] = (
        g["precipitation"].shift(-1).fillna(0.0)
        + g["precipitation"].shift(-2).fillna(0.0)
        + g["precipitation"].shift(-3).fillna(0.0)
    ).clip(lower=0.0)

    # Merge daily river discharge on (district, 00:00 timestamp) and interpolate per district
    discharge = pd.read_csv(RAW_DIR / "uttarakhand_river_discharge.csv")
    discharge["time"] = pd.to_datetime(discharge["time"])
    discharge = discharge.sort_values(["district", "time"]).drop_duplicates(subset=["district", "time"])

    weather = weather.merge(
        discharge[["district", "time", "river_discharge"]],
        on=["district", "time"],
        how="left",
    )
    weather = weather.sort_values(["district", "time"]).reset_index(drop=True)
    weather["river_discharge"] = (
        weather.groupby("district", sort=False)["river_discharge"]
        .transform(lambda s: s.interpolate(method="linear").ffill().bfill())
        .fillna(0.0)
    )

    # Convert river discharge -> river_level_m using shared hydrology_utils helper
    weather["river_level_m"] = discharge_to_river_level_m(weather["river_discharge"])
    weather["river_level_change_1h_m"] = (
        weather.groupby("district", sort=False)["river_level_m"]
        .diff()
        .fillna(0.0)
        .clip(lower=-10.0, upper=20.0)
    )

    # Attach real static district terrain attributes
    weather["elevation_m"] = weather["district"].map(lambda d: terrain[d]["elevation_m"])
    weather["slope_degrees"] = weather["district"].map(lambda d: terrain[d]["slope_degrees"])
    weather["slope_angle_degrees"] = weather["slope_degrees"]
    weather["distance_to_river_m"] = weather["district"].map(lambda d: terrain[d]["distance_to_river_m"])
    weather["terrain_curvature"] = weather["district"].map(lambda d: terrain[d]["terrain_curvature"])
    weather["historical_landslide_density"] = weather["district"].map(
        lambda d: terrain[d]["historical_landslide_density"]
    )

    print(f"  - Feature table ready: {weather.shape[0]} hourly rows across {weather['district'].nunique()} districts")
    return weather


# ---------------------------------------------------------------------------
# 5. Label Disaster Windows & Sample Clean Balanced Datasets
# ---------------------------------------------------------------------------
def label_and_sample(
    weather: pd.DataFrame,
    windows: list[tuple[str, pd.Timestamp, pd.Timestamp]],
    target_col: str,
    feature_cols: list[str],
    out_path: Path,
) -> None:
    """
    Mark hours inside event windows as 1, exclude a +-7 day buffer around events
    from the normal pool, and sample a balanced 50% monsoon / 50% dry-season set of 0s.
    """
    is_event = pd.Series(False, index=weather.index)
    is_buffer = pd.Series(False, index=weather.index)

    # Build fast per-district masks
    for dist_name, start_ts, end_ts in windows:
        dist_mask = weather["district"] == dist_name
        is_event |= dist_mask & (weather["time"] >= start_ts) & (weather["time"] <= end_ts)
        buf_start = start_ts - pd.Timedelta(days=7)
        buf_end = end_ts + pd.Timedelta(days=7)
        is_buffer |= dist_mask & (weather["time"] >= buf_start) & (weather["time"] <= buf_end)

    pos_df = weather[is_event].copy()
    pos_df[target_col] = 1

    n_pos = len(pos_df)
    normal_pool = weather[~is_buffer].copy()
    is_monsoon = normal_pool["time"].dt.month.isin([6, 7, 8, 9])

    monsoon_pool = normal_pool[is_monsoon]
    dry_pool = normal_pool[~is_monsoon]

    # Sample equal monsoon & dry-season normal hours matching positive count (1:1 balance)
    n_monsoon = min(len(monsoon_pool), n_pos // 2)
    n_dry = min(len(dry_pool), n_pos - n_monsoon)

    neg_monsoon = monsoon_pool.sample(n=n_monsoon, random_state=42)
    neg_dry = dry_pool.sample(n=n_dry, random_state=42)
    neg_df = pd.concat([neg_monsoon, neg_dry], ignore_index=True)
    neg_df[target_col] = 0

    final_df = pd.concat([pos_df, neg_df], ignore_index=True)
    final_df = final_df[feature_cols + [target_col]].copy()

    # Round float features cleanly while preserving numeric precision
    for col in feature_cols:
        final_df[col] = final_df[col].astype(float).round(4)
    final_df[target_col] = final_df[target_col].astype(int)

    # Shuffle reproducibly
    final_df = final_df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    final_df.to_csv(out_path, index=False)


def print_verification_report(name: str, csv_path: Path, target_col: str) -> None:
    df = pd.read_csv(csv_path)
    print(f"\n--- Verification Report: {name} ({csv_path.name}) ---")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("Missing values per column:")
    print(df.isna().sum().to_string())
    print("\nClass balance (value_counts):")
    print(df[target_col].value_counts().sort_index().to_string())
    print("\nFirst 3 POSITIVE disaster rows (1):")
    print(df[df[target_col] == 1].head(3).to_string(index=False))
    print("\nFirst 3 NORMAL rows (0):")
    print(df[df[target_col] == 0].head(3).to_string(index=False))


def main() -> None:
    print("=" * 70)
    print("HimaRakshak Step 3: Real Uttarakhand Feature Engineering")
    print("=" * 70)

    terrain = fetch_district_terrain()
    flood_windows, flood_counts = parse_flood_events()
    landslide_windows, landslide_counts = parse_landslide_events()
    terrain = save_metadata_and_geojson(terrain, flood_counts, landslide_counts)

    weather = build_hourly_feature_table(terrain)

    print("\n[5/5] Building balanced real_flood_training.csv & real_landslide_training.csv...")
    flood_out = DATA_DIR / "real_flood_training.csv"
    landslide_out = DATA_DIR / "real_landslide_training.csv"

    label_and_sample(weather, flood_windows, "flood_event", FLOOD_FEATURES, flood_out)
    label_and_sample(weather, landslide_windows, "landslide_event", LANDSLIDE_FEATURES, landslide_out)

    print_verification_report("Real Flood Dataset", flood_out, "flood_event")
    print_verification_report("Real Landslide Dataset", landslide_out, "landslide_event")
    print("\nStep 3 feature engineering completed successfully!")


if __name__ == "__main__":
    main()
