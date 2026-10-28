import React, { useState } from 'react';
import {
  Waves,
  AlertTriangle,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Info,
  Clock,
  Cpu,
  Layers,
  Sparkles,
  CheckCircle,
  RotateCcw,
  Sliders
} from 'lucide-react';
import { api } from '../services/api';
import { RiskBadge } from '../components/RiskBadge';

interface FloodAssessmentPageProps {
  currentWeather?: any;
}

export const FloodAssessmentPage: React.FC<FloodAssessmentPageProps> = ({ currentWeather }) => {
  // Input parameters state
  const [locationName, setLocationName] = useState('Chamoli Gorge (Alaknanda Riverbed)');
  const [rainfall1h, setRainfall1h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_1h_mm || 12.0
  );
  const [rainfall3h, setRainfall3h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_3h_mm || 28.0
  );
  const [rainfall6h, setRainfall6h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_6h_mm || 48.0
  );
  const [rainfall24h, setRainfall24h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_24h_mm || 75.0
  );
  const [forecastPrecip, setForecastPrecip] = useState(15.0);
  const [soilMoisture, setSoilMoisture] = useState(0.72);
  const [riverLevel, setRiverLevel] = useState(4.2);
  const [riverLevelChange, setRiverLevelChange] = useState(0.8);
  const [elevation, setElevation] = useState(1150);
  const [slope, setSlope] = useState(24);
  const [distanceToRiver, setDistanceToRiver] = useState(65);

  // Assessment results state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  // Presets
  const applyPreset = (preset: 'current' | 'cloudburst' | 'monsoon' | 'baseline') => {
    if (preset === 'current') {
      const acc = currentWeather?.rainfall_accumulations || {};
      setRainfall1h(acc.rainfall_1h_mm || 6.5);
      setRainfall3h(acc.rainfall_3h_mm || 14.2);
      setRainfall6h(acc.rainfall_6h_mm || 24.8);
      setRainfall24h(acc.rainfall_24h_mm || 48.0);
      setRiverLevel(3.2);
      setRiverLevelChange(0.2);
      setSoilMoisture(0.65);
    } else if (preset === 'cloudburst') {
      setRainfall1h(68.0);
      setRainfall3h(125.0);
      setRainfall6h(165.0);
      setRainfall24h(210.0);
      setForecastPrecip(45.0);
      setRiverLevel(8.4);
      setRiverLevelChange(3.1);
      setSoilMoisture(0.95);
      setDistanceToRiver(40);
    } else if (preset === 'monsoon') {
      setRainfall1h(25.0);
      setRainfall3h(55.0);
      setRainfall6h(90.0);
      setRainfall24h(140.0);
      setForecastPrecip(22.0);
      setRiverLevel(5.6);
      setRiverLevelChange(1.2);
      setSoilMoisture(0.82);
    } else {
      setRainfall1h(2.0);
      setRainfall3h(4.0);
      setRainfall6h(8.0);
      setRainfall24h(14.0);
      setForecastPrecip(1.0);
      setRiverLevel(2.1);
      setRiverLevelChange(0.0);
      setSoilMoisture(0.45);
    }
  };

  // Perform inference via real FastAPI endpoint
  const handleRunAssessment = async () => {
    try {
      setLoading(true);
      setError(null);
      const payload = {
        rainfall_1h_mm: parseFloat(rainfall1h as any),
        rainfall_3h_mm: parseFloat(rainfall3h as any),
        rainfall_6h_mm: parseFloat(rainfall6h as any),
        rainfall_24h_mm: parseFloat(rainfall24h as any),
        forecast_precip_next3h_mm: parseFloat(forecastPrecip as any),
        soil_moisture_fraction: parseFloat(soilMoisture as any),
        river_level_m: parseFloat(riverLevel as any),
        river_level_change_1h_m: parseFloat(riverLevelChange as any),
        elevation_m: parseFloat(elevation as any),
        slope_degrees: parseFloat(slope as any),
        distance_to_river_m: parseFloat(distanceToRiver as any)
      };

      const res = await api.predictFlood(payload);
      setResult(res);
    } catch (err: any) {
      console.error('Failed to run flood prediction:', err);
      setError(err.message || 'Error communicating with FastAPI model endpoint.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E293B] pb-4">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-950 border border-sky-800 text-sky-400">
              <Waves className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-black font-mono tracking-tight text-white">
              Flash-Flood Predictive Assessment
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Catchment-scale hydro-meteorological model running XGBoost inference with TreeExplainer SHAP attribution.
          </p>
        </div>

        {/* Model Pipeline Status Indicator */}
        <div className="flex items-center gap-2">
          <span className="flex items-center gap-1.5 rounded-lg border border-slate-800 bg-[#141D2E] px-3 py-1.5 font-mono text-xs text-slate-300">
            <Cpu className="h-3.5 w-3.5 text-cyan-400" />
            <span>XGBoost Classifier v2.1</span>
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 ml-1" />
          </span>
        </div>
      </div>

      {/* Preset selector bar */}
      <div className="rounded-xl border border-[#1E293B] bg-[#141D2E] p-3 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2 text-slate-300 font-medium">
          <Sparkles className="h-4 w-4 text-cyan-400" />
          <span>Quick Scenario Presets:</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => applyPreset('current')}
            className="rounded-lg border border-slate-700 bg-[#0B1120] px-3 py-1 text-slate-300 hover:border-cyan-500 hover:text-white transition-colors"
          >
            Current Telemetry
          </button>
          <button
            onClick={() => applyPreset('cloudburst')}
            className="rounded-lg border border-rose-800/80 bg-rose-950/40 px-3 py-1 text-rose-300 hover:bg-rose-900/60 transition-colors"
          >
            Extreme Cloudburst (+68mm/h)
          </button>
          <button
            onClick={() => applyPreset('monsoon')}
            className="rounded-lg border border-amber-800/80 bg-amber-950/40 px-3 py-1 text-amber-300 hover:bg-amber-900/60 transition-colors"
          >
            Sustained Monsoon Surge
          </button>
          <button
            onClick={() => applyPreset('baseline')}
            className="rounded-lg border border-slate-700 bg-[#0B1120] px-3 py-1 text-slate-400 hover:border-slate-500 hover:text-white transition-colors"
          >
            Baseline Dry Weather
          </button>
        </div>
      </div>

      {/* Two Column Layout: Inputs on Left (7 cols), Model Outputs on Right (5 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Form Controls */}
        <div className="lg:col-span-7 space-y-4">
          <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-5">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <span className="text-sm font-bold text-white flex items-center gap-2">
                <Sliders className="h-4 w-4 text-cyan-400" />
                Physical Model Parameters
              </span>
              <span className="text-[11px] font-mono text-cyan-400">11 Hydro Features</span>
            </div>

            {/* Target Location */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">
                Target Catchment / Cross-Section Location
              </label>
              <select
                value={locationName}
                onChange={(e) => setLocationName(e.target.value)}
                className="w-full rounded-xl border border-slate-800 bg-[#0B1120] px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
              >
                <option value="Chamoli Gorge (Alaknanda Riverbed)">Chamoli Gorge (Alaknanda Riverbed)</option>
                <option value="Nandaprayag Confluence (Mandakini/Alaknanda)">Nandaprayag Confluence (Mandakini/Alaknanda)</option>
                <option value="Pipalkoti Upper Terrace">Pipalkoti Upper Terrace</option>
                <option value="Karnaprayag Confluence Sector">Karnaprayag Confluence Sector</option>
                <option value="Gauchar Floodplain Low-Terrace">Gauchar Floodplain Low-Terrace</option>
                <option value="Helang Ravine Channel">Helang Ravine Channel</option>
              </select>
            </div>

            {/* Precipitation Inputs */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                Precipitation Accumulation (mm)
              </span>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">1-Hour Rain</label>
                  <input
                    type="number"
                    value={rainfall1h}
                    onChange={(e) => setRainfall1h(parseFloat(e.target.value) || 0)}
                    min={0}
                    max={300}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">3-Hour Rain</label>
                  <input
                    type="number"
                    value={rainfall3h}
                    onChange={(e) => setRainfall3h(parseFloat(e.target.value) || 0)}
                    min={0}
                    max={600}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">6-Hour Rain</label>
                  <input
                    type="number"
                    value={rainfall6h}
                    onChange={(e) => setRainfall6h(parseFloat(e.target.value) || 0)}
                    min={0}
                    max={1000}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">24-Hour Rain</label>
                  <input
                    type="number"
                    value={rainfall24h}
                    onChange={(e) => setRainfall24h(parseFloat(e.target.value) || 0)}
                    min={0}
                    max={2000}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Hydrological Stage Inputs */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                River Stage & Catchment Dynamics
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">River Stage (m)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={riverLevel}
                    onChange={(e) => setRiverLevel(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Stage Surge Rate (m/h)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={riverLevelChange}
                    onChange={(e) => setRiverLevelChange(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Forecast +3h (mm)</label>
                  <input
                    type="number"
                    value={forecastPrecip}
                    onChange={(e) => setForecastPrecip(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Geomorphology Inputs */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                Geomorphology & Soil Saturation
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">Distance to River (m)</label>
                  <input
                    type="number"
                    value={distanceToRiver}
                    onChange={(e) => setDistanceToRiver(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Slope Gradient (°)</label>
                  <input
                    type="number"
                    value={slope}
                    onChange={(e) => setSlope(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Soil Moisture (0.0-1.0)</label>
                  <input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    value={soilMoisture}
                    onChange={(e) => setSoilMoisture(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Action Button */}
            <button
              onClick={handleRunAssessment}
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 rounded-xl bg-cyan-500 py-3 font-mono text-xs font-bold text-slate-950 hover:bg-cyan-400 transition-all shadow-lg hover:shadow-cyan-500/20 disabled:opacity-50"
            >
              {loading ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-slate-950 border-t-transparent" />
                  <span>Executing XGBoost Inference & SHAP Calculation...</span>
                </>
              ) : (
                <>
                  <Waves className="h-4 w-4" />
                  <span>Execute Flash-Flood Risk Assessment</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right Column: Model Output & Explainability */}
        <div className="lg:col-span-5 space-y-4">
          {error && (
            <div className="rounded-xl border border-rose-800 bg-rose-950/80 p-4 text-xs text-rose-200 flex items-start gap-2">
              <AlertTriangle className="h-4 w-4 text-rose-400 shrink-0 mt-0.5" />
              <div>
                <strong className="block font-bold">Inference Error:</strong>
                <span>{error}</span>
              </div>
            </div>
          )}

          {result ? (
            <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-5">
              <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
                <span className="text-xs font-mono uppercase text-slate-400">Prediction Telemetry</span>
                <RiskBadge level={result.risk_category} size="md" />
              </div>

              {/* Probability & Risk Score */}
              <div className="rounded-xl border border-[#1E293B] bg-[#0B1120] p-4 text-center">
                <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
                  Estimated Flood Inundation Probability
                </span>
                <div className="mt-1 flex items-baseline justify-center gap-1">
                  <span className="text-4xl font-black font-mono text-cyan-400">
                    {(result.estimated_probability * 100).toFixed(1)}%
                  </span>
                  <span className="text-xs text-slate-400">posterior</span>
                </div>
                <div className="mt-3 w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 ${
                      result.estimated_probability > 0.75
                        ? 'bg-rose-500'
                        : result.estimated_probability > 0.5
                        ? 'bg-amber-500'
                        : result.estimated_probability > 0.25
                        ? 'bg-yellow-500'
                        : 'bg-emerald-500'
                    }`}
                    style={{ width: `${Math.min(100, result.estimated_probability * 100)}%` }}
                  />
                </div>
              </div>

              {/* Plain-Language Explanation */}
              <div className="rounded-xl border border-cyan-900/50 bg-cyan-950/20 p-3.5 text-xs text-cyan-200 space-y-1">
                <div className="flex items-center gap-1.5 font-bold text-cyan-400">
                  <Info className="h-4 w-4" />
                  <span>Model Interpretation</span>
                </div>
                <p className="text-slate-300 leading-relaxed text-[11px]">{result.plain_explanation}</p>
              </div>

              {/* SHAP / Feature Contributions */}
              {result.contributing_features && result.contributing_features.length > 0 && (
                <div className="space-y-2">
                  <span className="text-xs font-mono uppercase text-slate-400">
                    Top Contributing Factors (SHAP Values)
                  </span>
                  <div className="space-y-1.5">
                    {result.contributing_features.slice(0, 5).map((feat: any, idx: number) => {
                      const isRiskInc = feat.direction === 'increases_risk';
                      return (
                        <div
                          key={idx}
                          className="flex items-center justify-between rounded-lg border border-slate-800/80 bg-[#0B1120] p-2 text-xs"
                        >
                          <div className="flex items-center gap-2 truncate pr-2">
                            {isRiskInc ? (
                              <TrendingUp className="h-3.5 w-3.5 text-rose-400 shrink-0" />
                            ) : (
                              <TrendingDown className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                            )}
                            <span className="text-slate-200 truncate">{feat.label}</span>
                          </div>
                          <div className="flex items-center gap-2 font-mono text-[11px] shrink-0">
                            <span className="text-slate-400">{feat.value}</span>
                            <span
                              className={`rounded px-1.5 py-0.2 text-[9px] font-bold ${
                                isRiskInc ? 'bg-rose-950 text-rose-300' : 'bg-emerald-950 text-emerald-300'
                              }`}
                            >
                              {isRiskInc ? '+Risk' : '-Risk'}
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Metadata & Timestamp */}
              <div className="border-t border-[#1E293B] pt-3 text-[10px] font-mono text-slate-400 space-y-1">
                <div className="flex justify-between">
                  <span>Model:</span>
                  <strong className="text-slate-200">{result.model_name} (v{result.model_version})</strong>
                </div>
                <div className="flex justify-between">
                  <span>Timestamp:</span>
                  <span className="text-slate-300">{new Date(result.prediction_timestamp).toLocaleTimeString()}</span>
                </div>
                <div className="mt-2 text-amber-400/90 text-[10px]">
                  <strong>Validation Note:</strong> {result.limitations}
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-2xl border border-dashed border-slate-800 bg-[#141D2E]/50 p-8 text-center text-xs text-slate-400 space-y-3">
              <Waves className="mx-auto h-10 w-10 text-slate-600" />
              <div className="font-bold text-slate-300">Awaiting Assessment Trigger</div>
              <p className="max-w-xs mx-auto text-[11px] text-slate-400">
                Adjust hydrological parameters on the left or select a preset, then click &ldquo;Execute Flash-Flood Risk Assessment&rdquo; to query the machine learning model.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
