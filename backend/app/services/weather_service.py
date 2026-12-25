"""
Weather & Hydrology Service for HimaRakshak.

In `live` mode (and when no demo simulation override is active), this service
fetches real-time weather and river discharge data from Open-Meteo's free APIs
(no API key required):
1. Forecast API (https://api.open-meteo.com/v1/forecast):
   Retrieves the past 7 days + next 24h of hourly rainfall, soil moisture,
   temperature, humidity, wind speed, and surface pressure to compute exact
   1h, 3h, 6h, 24h, 7-day antecedent, and next-3h rainfall accumulations.
2. Flood API (https://flood-api.open-meteo.com/v1/flood):
   Retrieves real GloFAS daily river discharge (m3/s) and converts it into
   river_level_m and river_level_change_1h_m via hydrology_utils.

Key production safeguards:
- Multi-district requests are batched into just 2 Open-Meteo HTTP calls total
  (comma-separated latitude/longitude lists) instead of 26 concurrent calls.
- Explicit User-Agent, 15s timeout, and 1 retry with short backoff on HTTP 429/5xx.
- 10-minute fresh cache + up to 2-hour stale-while-error live cache per coordinate.
- Partial resilience: if Forecast succeeds (200) while Flood fails/rate-limits,
  live weather stays `data_mode="live"` using cached or calm baseline discharge.
"""

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx
import pandas as pd

from app.config import settings
from app.schemas import HourlyForecastItem, WeatherObservation, WeatherResponse
from app.services.hydrology_utils import discharge_to_river_level_m

logger = logging.getLogger("himarakshak.weather")

OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_FLOOD_URL = "https://flood-api.open-meteo.com/v1/flood"
OPEN_METEO_HEADERS = {
    "User-Agent": "HimaRakshak-EWS/1.0 (+https://github.com/shaquibhassan9/HimaRakshak)"
}

OPEN_METEO_TIMEOUT_SECONDS = 15.0
CACHE_TTL_SECONDS = 600        # 10-minute fresh in-memory cache
STALE_CACHE_TTL_SECONDS = 7200 # 2-hour stale-while-error cache for transient 429/5xx
RETRY_STATUS_CODES = {429, 500, 502, 503, 504}
DEFAULT_RIVER_DISCHARGE_M3S = 15.0


def _safe_float(val: Any, default: float = 0.0) -> float:
    """Safely convert an API field to float, returning default for None/NaN."""
    if val is None:
        return default
    try:
        f = float(val)
        return default if pd.isna(f) else f
    except (TypeError, ValueError):
        return default


def _sum_window(values: List[Any], start_idx: int, end_idx: int) -> float:
    """Sum numeric entries in values[start_idx:end_idx], treating None as 0.0."""
    s = max(0, start_idx)
    e = min(len(values), end_idx)
    return round(sum(_safe_float(values[i], 0.0) for i in range(s, e)), 2)


def _weather_code_to_text(code: Optional[float]) -> str:
    """Translate WMO weather code from Open-Meteo into plain English."""
    if code is None:
        return "Cloudy / Mountain Weather"
    c = int(code)
    if c == 0:
        return "Clear Sky"
    if c in (1, 2, 3):
        return "Partly Cloudy"
    if c in (45, 48):
        return "Mountain Fog"
    if c in (51, 53, 55, 56, 57):
        return "Light Drizzle"
    if c in (61, 63, 65, 80, 81, 82):
        return "Monsoon Rain / Showers" if c in (63, 65, 81, 82) else "Light Rain"
    if c in (71, 73, 75, 77, 85, 86):
        return "Snow / Sleet"
    if c in (95, 96, 99):
        return "Thunderstorm & Heavy Rain"
    return "Variable Mountain Conditions"


class WeatherService:
    def __init__(self):
        self.api_key = settings.GOOGLE_WEATHER_API_KEY
        self.last_update: Optional[datetime] = None
        self.cached_weather: Optional[WeatherResponse] = None
        # Per-coordinate live cache: {(lat, lon): (cached_at_utc, WeatherResponse)}
        self._coord_cache: Dict[Tuple[float, float], Tuple[datetime, WeatherResponse]] = {}
        # Last known live river discharge per coordinate: {(lat, lon): (river_q, prev_q)}
        self._discharge_cache: Dict[Tuple[float, float], Tuple[float, float]] = {}
        self.simulation_mode: str = "normal"  # normal, heavy_cloudburst, extreme_monsoon
        self.simulated_rainfall_override: Optional[Dict[str, float]] = None

    def set_simulation(
        self,
        mode: str,
        rainfall_1h: float = 65.0,
        rainfall_6h: float = 145.0,
        river_surge: float = 2.4,
    ):
        """Simulate heavy weather scenarios for testing & hackathon demonstration."""
        self.simulation_mode = mode
        self.simulated_rainfall_override = {
            "rainfall_1h_mm": rainfall_1h,
            "rainfall_3h_mm": rainfall_1h * 1.8,
            "rainfall_6h_mm": rainfall_6h,
            "rainfall_24h_mm": rainfall_6h * 1.6,
            "river_level_surge_m": river_surge,
        }

    def reset_simulation(self):
        """Reset back to default normal conditions."""
        self.simulation_mode = "normal"
        self.simulated_rainfall_override = None

    async def _request_with_retry(
        self,
        http_client: httpx.AsyncClient,
        url: str,
        params: Dict[str, Any],
        api_label: str,
    ) -> Tuple[Optional[Any], Optional[str]]:
        """Execute an Open-Meteo GET request with explicit User-Agent and 1 retry on 429/5xx."""
        last_error: Optional[str] = None
        for attempt in range(2):
            try:
                resp = await http_client.get(url, params=params, headers=OPEN_METEO_HEADERS)
                if resp.status_code == 200:
                    return resp.json(), None

                last_error = f"Open-Meteo {api_label} HTTP {resp.status_code}"
                logger.warning("%s (attempt %d/2)", last_error, attempt + 1)
                print(f"[WARN] {last_error} (attempt {attempt + 1}/2)")

                if resp.status_code in RETRY_STATUS_CODES and attempt == 0:
                    await asyncio.sleep(1.5)
                    continue
                return None, last_error
            except Exception as exc:
                last_error = f"Open-Meteo {api_label} error: {type(exc).__name__}: {exc}"
                logger.warning("%s (attempt %d/2)", last_error, attempt + 1)
                print(f"[WARN] {last_error} (attempt {attempt + 1}/2)")
                if attempt == 0:
                    await asyncio.sleep(1.5)
                    continue
                return None, last_error

        return None, last_error

    async def _fetch_open_meteo_batch(
        self,
        coords: List[Tuple[float, float]],
        client: Optional[httpx.AsyncClient] = None,
    ) -> Tuple[Optional[List[Dict[str, Any]]], Optional[List[Dict[str, Any]]], Optional[str], Optional[str]]:
        """
        Fetch forecast + river discharge for 1 or more coordinates using at most
        2 HTTP calls total (comma-separated latitude/longitude parameters).
        """
        if not coords:
            return [], [], None, None

        lat_str = ",".join(str(lat) for lat, _ in coords)
        lon_str = ",".join(str(lon) for _, lon in coords)

        forecast_params = {
            "latitude": lat_str,
            "longitude": lon_str,
            "past_days": 7,
            "forecast_days": 1,
            "current": (
                "temperature_2m,relative_humidity_2m,precipitation,rain,"
                "wind_speed_10m,surface_pressure,weather_code"
            ),
            "hourly": (
                "precipitation,rain,soil_moisture_0_to_7cm,temperature_2m,"
                "relative_humidity_2m,wind_speed_10m,surface_pressure"
            ),
            "timezone": "Asia/Kolkata",
        }
        flood_params = {
            "latitude": lat_str,
            "longitude": lon_str,
            "past_days": 2,
            "forecast_days": 1,
            "daily": "river_discharge",
            "timezone": "Asia/Kolkata",
        }

        async def _run(http_client: httpx.AsyncClient):
            return await asyncio.gather(
                self._request_with_retry(http_client, OPEN_METEO_FORECAST_URL, forecast_params, "Forecast API"),
                self._request_with_retry(http_client, OPEN_METEO_FLOOD_URL, flood_params, "Flood API"),
            )

        if client is not None:
            (w_json, w_err), (f_json, f_err) = await _run(client)
        else:
            async with httpx.AsyncClient(timeout=OPEN_METEO_TIMEOUT_SECONDS) as owned_client:
                (w_json, w_err), (f_json, f_err) = await _run(owned_client)

        def _normalize_list(payload: Any) -> Optional[List[Dict[str, Any]]]:
            if payload is None:
                return None
            if isinstance(payload, list):
                return payload
            if isinstance(payload, dict):
                return [payload]
            return None

        return _normalize_list(w_json), _normalize_list(f_json), w_err, f_err

    def _build_live_weather_response(
        self,
        lat: float,
        lon: float,
        w_json: Dict[str, Any],
        f_json: Optional[Dict[str, Any]],
        flood_error: Optional[str] = None,
    ) -> Optional[WeatherResponse]:
        """Parse one Open-Meteo Forecast block (+ optional Flood block) into WeatherResponse."""
        hourly = w_json.get("hourly", {})
        current_block = w_json.get("current", {})
        times: List[str] = hourly.get("time", [])
        if not times:
            return None

        cache_key = (round(lat, 4), round(lon, 4))

        # Match Open-Meteo's current timestamp hour inside the hourly array
        cur_time_str = str(current_block.get("time", ""))
        cur_hour_prefix = cur_time_str[:13]  # e.g. "2026-12-25T23"
        cur_idx = len(times) - 1
        for i, t in enumerate(times):
            if t.startswith(cur_hour_prefix):
                cur_idx = i
                break

        precip = hourly.get("precipitation", [])
        soil = hourly.get("soil_moisture_0_to_7cm", [])
        temps = hourly.get("temperature_2m", [])
        hums = hourly.get("relative_humidity_2m", [])
        winds = hourly.get("wind_speed_10m", [])
        pressures = hourly.get("surface_pressure", [])

        r1h = round(_safe_float(precip[cur_idx] if cur_idx < len(precip) else 0.0), 2)
        r3h = _sum_window(precip, cur_idx - 2, cur_idx + 1)
        r6h = _sum_window(precip, cur_idx - 5, cur_idx + 1)
        r24h = _sum_window(precip, cur_idx - 23, cur_idx + 1)
        r7d = _sum_window(precip, cur_idx - 167, cur_idx + 1)
        next3h = _sum_window(precip, cur_idx + 1, cur_idx + 4)

        soil_moisture = round(
            min(1.0, max(0.0, _safe_float(soil[cur_idx] if cur_idx < len(soil) else None, 0.35))),
            4,
        )

        # Parse real river discharge; if Flood API temporarily fails, fall back only river
        # discharge to last cached coordinate discharge or calm baseline (keep data_mode="live").
        river_discharge = DEFAULT_RIVER_DISCHARGE_M3S
        prev_discharge = DEFAULT_RIVER_DISCHARGE_M3S
        data_source_note: Optional[str] = None

        daily = f_json.get("daily", {}) if isinstance(f_json, dict) else {}
        d_times: List[str] = daily.get("time", [])
        d_vals: List[Any] = daily.get("river_discharge", [])
        if d_times and d_vals:
            cur_date = times[cur_idx][:10]
            d_idx = len(d_times) - 1
            for i, dt_str in enumerate(d_times):
                if dt_str == cur_date:
                    d_idx = i
                    break
            river_discharge = _safe_float(d_vals[d_idx], default=-1.0)
            if river_discharge < 0:
                valid_vals = [_safe_float(v, -1.0) for v in d_vals if _safe_float(v, -1.0) >= 0]
                river_discharge = valid_vals[-1] if valid_vals else DEFAULT_RIVER_DISCHARGE_M3S
            prev_raw = d_vals[max(0, d_idx - 1)]
            prev_discharge = _safe_float(prev_raw, default=river_discharge)
            if prev_discharge < 0:
                prev_discharge = river_discharge
            self._discharge_cache[cache_key] = (river_discharge, prev_discharge)
        else:
            cached_q = self._discharge_cache.get(cache_key)
            if cached_q:
                river_discharge, prev_discharge = cached_q
                q_label = "cached river discharge"
            else:
                q_label = "calm baseline river discharge"
            err_detail = flood_error or "Flood API unavailable"
            data_source_note = f"Live weather active; using {q_label} ({err_detail})."

        river_level_m = float(discharge_to_river_level_m(river_discharge))
        prev_level_m = float(discharge_to_river_level_m(prev_discharge))
        river_change_1h_m = round((river_level_m - prev_level_m) / 24.0, 4)

        temp_c = round(
            _safe_float(current_block.get("temperature_2m"), _safe_float(temps[cur_idx], 18.0)),
            1,
        )
        humidity_pct = round(
            _safe_float(current_block.get("relative_humidity_2m"), _safe_float(hums[cur_idx], 70.0)),
            1,
        )
        wind_kmh = round(
            _safe_float(current_block.get("wind_speed_10m"), _safe_float(winds[cur_idx], 8.0)),
            1,
        )
        pressure_hpa = round(
            _safe_float(current_block.get("surface_pressure"), _safe_float(pressures[cur_idx], 1012.0)),
            1,
        )
        condition_text = _weather_code_to_text(current_block.get("weather_code"))
        precip_prob = round(min(98.0, 85.0 if r1h >= 1.0 else (45.0 if next3h > 0.2 else 10.0)), 1)

        current_obs = WeatherObservation(
            timestamp=datetime.now(timezone.utc).isoformat(),
            latitude=lat,
            longitude=lon,
            temperature_c=temp_c,
            humidity_pct=humidity_pct,
            precipitation_prob_pct=precip_prob,
            precipitation_amount_mm=r1h,
            wind_speed_kmh=wind_kmh,
            pressure_hpa=pressure_hpa,
            condition_text=condition_text,
            source="Open-Meteo Live Weather & GloFAS River API",
            data_mode="live",
        )

        forecast: List[HourlyForecastItem] = []
        for offset in range(1, 7):
            f_idx = cur_idx + offset
            if f_idx >= len(times):
                break
            f_precip = round(_safe_float(precip[f_idx] if f_idx < len(precip) else 0.0), 2)
            f_temp = round(_safe_float(temps[f_idx] if f_idx < len(temps) else temp_c, temp_c), 1)
            f_prob = round(min(98.0, 85.0 if f_precip >= 0.5 else (35.0 if f_precip > 0 else 10.0)), 1)
            forecast.append(
                HourlyForecastItem(
                    time=times[f_idx][-5:],
                    temperature_c=f_temp,
                    precipitation_prob_pct=f_prob,
                    precipitation_amount_mm=f_precip,
                    condition_text="Rain Showers" if f_precip > 0.2 else condition_text,
                )
            )

        return WeatherResponse(
            current=current_obs,
            forecast_6h=forecast,
            rainfall_accumulations={
                "rainfall_1h_mm": r1h,
                "rainfall_3h_mm": r3h,
                "rainfall_6h_mm": r6h,
                "rainfall_24h_mm": r24h,
                "antecedent_rainfall_7d_mm": r7d,
                "forecast_precip_next3h_mm": next3h,
                "soil_moisture_fraction": soil_moisture,
                "river_discharge_m3s": round(river_discharge, 2),
                "river_level_m": river_level_m,
                "river_level_change_1h_m": river_change_1h_m,
            },
            data_mode="live",
            disclaimer="Live observations from Open-Meteo Forecast API and GloFAS Flood API.",
            data_source_note=data_source_note,
        )

    def _stale_live_or_demo(
        self,
        lat: float,
        lon: float,
        now_utc: datetime,
        error_reason: str,
    ) -> Tuple[WeatherResponse, bool]:
        """
        Return stale live cache if < 2 hours old; otherwise return demo fallback with
        explicit fallback_reason. Returns (response, used_stale_cache).
        """
        cache_key = (round(lat, 4), round(lon, 4))
        cached_entry = self._coord_cache.get(cache_key)
        if cached_entry and (now_utc - cached_entry[0]).total_seconds() < STALE_CACHE_TTL_SECONDS:
            stale_resp = cached_entry[1].model_copy(
                update={
                    "data_source_note": f"Serving cached live observation (stale-while-error: {error_reason})",
                    "fallback_reason": error_reason,
                }
            )
            return stale_resp, True

        return self._get_demo_weather(lat, lon, fallback_reason=error_reason), False

    async def get_weather(
        self,
        lat: float = settings.DEFAULT_LAT,
        lon: float = settings.DEFAULT_LON,
        client: Optional[httpx.AsyncClient] = None,
    ) -> WeatherResponse:
        """
        Retrieve weather + river stage observations for (lat, lon).
        Reuses entries cached by get_weather_batch(), supports 10-min fresh cache
        and 2-hr stale-while-error live cache before falling back to demo data.
        """
        if self.simulation_mode != "normal" and self.simulated_rainfall_override:
            return self._generate_simulated_weather(lat, lon)

        cache_key = (round(lat, 4), round(lon, 4))
        now_utc = datetime.now(timezone.utc)

        if settings.APP_MODE == "live":
            cached_entry = self._coord_cache.get(cache_key)
            if cached_entry and (now_utc - cached_entry[0]).total_seconds() < CACHE_TTL_SECONDS:
                return cached_entry[1]

            w_list, f_list, w_err, f_err = await self._fetch_open_meteo_batch([(lat, lon)], client=client)
            if w_list:
                f_item = f_list[0] if f_list else None
                live_result = self._build_live_weather_response(lat, lon, w_list[0], f_item, flood_error=f_err)
                if live_result is not None:
                    self._coord_cache[cache_key] = (now_utc, live_result)
                    self.cached_weather = live_result
                    self.last_update = now_utc
                    return live_result

            err_reason = w_err or "Open-Meteo Forecast API returned empty hourly series"
            logger.error("Open-Meteo single-coord fetch failed for (%s, %s): %s", lat, lon, err_reason)
            resp, _ = self._stale_live_or_demo(lat, lon, now_utc, err_reason)
            return resp

        return self._get_demo_weather(lat, lon, fallback_reason="APP_MODE is set to demo")

    async def get_weather_batch(
        self,
        coords: List[Tuple[float, float]],
        client: Optional[httpx.AsyncClient] = None,
    ) -> Tuple[List[WeatherResponse], Dict[str, Any]]:
        """
        Fetch weather + river stage for all coordinates using just 2 batched Open-Meteo
        HTTP requests total, reusing 10-min fresh and 2-hr stale-while-error caches.
        """
        now_utc = datetime.now(timezone.utc)

        if self.simulation_mode != "normal" and self.simulated_rainfall_override:
            return (
                [self._generate_simulated_weather(lat, lon) for lat, lon in coords],
                {"cached": False, "stale": False, "data_source_note": None, "fallback_reason": None},
            )

        if settings.APP_MODE != "live":
            reason = "APP_MODE is set to demo"
            return (
                [self._get_demo_weather(lat, lon, fallback_reason=reason) for lat, lon in coords],
                {"cached": False, "stale": False, "data_source_note": "Demonstration mode active.", "fallback_reason": reason},
            )

        # Serve from per-coordinate cache if every coordinate is fresh (< 10 min)
        fresh_entries: List[Optional[WeatherResponse]] = []
        for lat, lon in coords:
            entry = self._coord_cache.get((round(lat, 4), round(lon, 4)))
            if entry and (now_utc - entry[0]).total_seconds() < CACHE_TTL_SECONDS:
                fresh_entries.append(entry[1])
            else:
                fresh_entries.append(None)

        if all(item is not None for item in fresh_entries):
            return (
                [item for item in fresh_entries if item is not None],
                {"cached": True, "stale": False, "data_source_note": None, "fallback_reason": None},
            )

        w_list, f_list, w_err, f_err = await self._fetch_open_meteo_batch(coords, client=client)

        results: List[WeatherResponse] = []
        stale_used = False
        fallback_reason: Optional[str] = None
        note: Optional[str] = None

        for idx, (lat, lon) in enumerate(coords):
            w_item = w_list[idx] if (w_list and idx < len(w_list)) else None
            f_item = f_list[idx] if (f_list and idx < len(f_list)) else None
            live_resp = (
                self._build_live_weather_response(lat, lon, w_item, f_item, flood_error=f_err)
                if w_item is not None
                else None
            )

            if live_resp is not None:
                cache_key = (round(lat, 4), round(lon, 4))
                self._coord_cache[cache_key] = (now_utc, live_resp)
                if abs(lat - settings.DEFAULT_LAT) < 0.01 and abs(lon - settings.DEFAULT_LON) < 0.01:
                    self.cached_weather = live_resp
                    self.last_update = now_utc
                if live_resp.data_source_note and note is None:
                    note = live_resp.data_source_note
                results.append(live_resp)
            else:
                err_reason = w_err or "Open-Meteo batched Forecast response missing coordinate"
                fallback_reason = fallback_reason or err_reason
                resp, was_stale = self._stale_live_or_demo(lat, lon, now_utc, err_reason)
                if was_stale:
                    stale_used = True
                    note = note or resp.data_source_note
                else:
                    note = note or resp.data_source_note
                results.append(resp)

        if fallback_reason:
            logger.error("Open-Meteo batch fallback triggered: %s", fallback_reason)

        return results, {
            "cached": False,
            "stale": stale_used,
            "data_source_note": note,
            "fallback_reason": fallback_reason,
        }

    def _get_demo_weather(
        self,
        lat: float,
        lon: float,
        fallback_reason: Optional[str] = None,
    ) -> WeatherResponse:
        """Loads baseline demonstration weather observations from sample_weather.csv."""
        now = datetime.now(timezone.utc)

        if settings.SAMPLE_WEATHER_PATH.exists():
            try:
                df = pd.read_csv(settings.SAMPLE_WEATHER_PATH)
                latest = df.iloc[-1]
                temp = float(latest["temperature_c"])
                humidity = float(latest["humidity_pct"])
                precip_prob = float(latest["precipitation_prob_pct"])
                precip_amount = float(latest["precipitation_amount_mm"])
                wind_speed = float(latest["wind_speed_kmh"])
                pressure = float(latest["pressure_hpa"])
                condition = str(latest["condition_text"])
                r1h = float(latest["rainfall_1h_mm"])
                r3h = float(latest["rainfall_3h_mm"])
                r6h = float(latest["rainfall_6h_mm"])
                r24h = float(latest["rainfall_24h_mm"])
            except Exception:
                temp, humidity, precip_prob, precip_amount, wind_speed, pressure = 16.5, 82.0, 65.0, 6.5, 14.0, 1010.5
                condition = "Moderate Monsoon Rain"
                r1h, r3h, r6h, r24h = 6.5, 14.2, 24.8, 48.0
        else:
            temp, humidity, precip_prob, precip_amount, wind_speed, pressure = 16.5, 82.0, 65.0, 6.5, 14.0, 1010.5
            condition = "Moderate Monsoon Rain"
            r1h, r3h, r6h, r24h = 6.5, 14.2, 24.8, 48.0

        current = WeatherObservation(
            timestamp=now.isoformat(),
            latitude=lat,
            longitude=lon,
            temperature_c=temp,
            humidity_pct=humidity,
            precipitation_prob_pct=precip_prob,
            precipitation_amount_mm=precip_amount,
            wind_speed_kmh=wind_speed,
            pressure_hpa=pressure,
            condition_text=condition,
            source="Demonstration Weather Archive (Offline Fallback)",
            data_mode="demo",
        )

        forecast = [
            HourlyForecastItem(
                time=(now + timedelta(hours=i)).strftime("%H:%M"),
                temperature_c=round(temp - i * 0.3, 1),
                precipitation_prob_pct=min(95.0, round(precip_prob + i * 4, 1)),
                precipitation_amount_mm=round(precip_amount + i * 1.5, 1),
                condition_text="Heavy Monsoon Showers" if i > 3 else condition,
            )
            for i in range(1, 7)
        ]

        note = (
            f"Fallback to demonstration archive ({fallback_reason})."
            if fallback_reason
            else "Fallback to demonstration weather archive."
        )

        return WeatherResponse(
            current=current,
            forecast_6h=forecast,
            rainfall_accumulations={
                "rainfall_1h_mm": r1h,
                "rainfall_3h_mm": r3h,
                "rainfall_6h_mm": r6h,
                "rainfall_24h_mm": r24h,
            },
            data_mode="demo",
            disclaimer="DEMONSTRATION MODE: Fallback meteorological observations when live API is offline or disabled.",
            data_source_note=note,
            fallback_reason=fallback_reason,
        )

    def _generate_simulated_weather(self, lat: float, lon: float) -> WeatherResponse:
        """Generates extreme rainfall simulation weather profile."""
        now = datetime.now(timezone.utc)
        r_override = self.simulated_rainfall_override or {}
        r1h = r_override.get("rainfall_1h_mm", 68.0)
        r3h = r_override.get("rainfall_3h_mm", 115.0)
        r6h = r_override.get("rainfall_6h_mm", 160.0)
        r24h = r_override.get("rainfall_24h_mm", 220.0)

        current = WeatherObservation(
            timestamp=now.isoformat(),
            latitude=lat,
            longitude=lon,
            temperature_c=14.2,
            humidity_pct=98.0,
            precipitation_prob_pct=99.0,
            precipitation_amount_mm=r1h,
            wind_speed_kmh=38.5,
            pressure_hpa=998.0,
            condition_text="SIMULATED: Severe Cloudburst & Intense Downpour",
            source="Simulated High-Impact Scenario Engine",
            data_mode="demo",
        )

        forecast = [
            HourlyForecastItem(
                time=(now + timedelta(hours=i)).strftime("%H:%M"),
                temperature_c=round(14.0 - i * 0.4, 1),
                precipitation_prob_pct=99.0,
                precipitation_amount_mm=round(max(15.0, r1h - i * 8.0), 1),
                condition_text="Torrential Storm",
            )
            for i in range(1, 7)
        ]

        return WeatherResponse(
            current=current,
            forecast_6h=forecast,
            rainfall_accumulations={
                "rainfall_1h_mm": r1h,
                "rainfall_3h_mm": r3h,
                "rainfall_6h_mm": r6h,
                "rainfall_24h_mm": r24h,
            },
            data_mode="demo",
            disclaimer="SIMULATION ACTIVE: Heavy cloudburst scenario in progress (demonstration only).",
        )


weather_service = WeatherService()
