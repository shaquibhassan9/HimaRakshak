import React, { useState } from 'react';
import {
  MountainSnow,
  AlertTriangle,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Info,
  Clock,
  Cpu,
  Layers,
  Sparkles,
  Sliders,
  ShieldAlert,
  Compass
} from 'lucide-react';
import { api } from '../services/api';
import { RiskBadge } from '../components/RiskBadge';

interface LandslideAssessmentPageProps {
  currentWeather?: any;
}

export const LandslideAssessmentPage: React.FC<LandslideAssessmentPageProps> = ({ currentWeather }) => {
  // Input parameters state
  const [slopeSector, setSlopeSector] = useState('Helang - Pipalkoti Dip-Slope Scarp (NH-07)');
  const [rainfall1h, setRainfall1h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_1h_mm || 14.0
  );
  const [rainfall3h, setRainfall3h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_3h_mm || 32.0
  );
  const [rainfall6h, setRainfall6h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_6h_mm || 58.0
  );
  const [rainfall24h, setRainfall24h] = useState(
    currentWeather?.rainfall_accumulations?.rainfall_24h_mm || 95.0
  );
  const [antecedent7d, setAntecedent7d] = useState(140.0);
  const [soilMoisture, setSoilMoisture] = useState(0.78);
  const [slopeAngle, setSlopeAngle] = useState(38.0);
  const [elevation, setElevation] = useState(1650);
  const [terrainCurvature, setTerrainCurvature] = useState(0.24);
  const [historicalDensity, setHistoricalDensity] = useState(0.45);

  // Results state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  // Presets
  const applyPreset = (preset: 'steep_scarp' | 'saturated' | 'gentle' | 'current') => {
    if (preset === 'steep_scarp') {
      setSlopeAngle(44.0);
      setTerrainCurvature(0.45);
      setHistoricalDensity(0.85);
      setRainfall1h(48.0);
      setRainfall6h(120.0);
      setAntecedent7d(220.0);
      setSoilMoisture(0.92);
    } else if (preset === 'saturated') {
      setSlopeAngle(32.0);
      setTerrainCurvature(0.18);
      setHistoricalDensity(0.40);
      setRainfall1h(22.0);
      setRainfall6h(85.0);
      setAntecedent7d(310.0);
      setSoilMoisture(0.96);
    } else if (preset === 'gentle') {
      setSlopeAngle(14.0);
      setTerrainCurvature(-0.10);
      setHistoricalDensity(0.05);
      setRainfall1h(5.0);
      setRainfall6h(15.0);
      setAntecedent7d(40.0);
      setSoilMoisture(0.40);
    } else {
      const acc = currentWeather?.rainfall_accumulations || {};
      setRainfall1h(acc.rainfall_1h_mm || 8.0);
      setRainfall3h(acc.rainfall_3h_mm || 18.0);
      setRainfall6h(acc.rainfall_6h_mm || 35.0);
      setRainfall24h(acc.rainfall_24h_mm || 65.0);
      setAntecedent7d(120.0);
      setSoilMoisture(0.68);
    }
  };

  const handleRunAssessment = async () => {
    try {
      setLoading(true);
      setError(null);
      const payload = {
        rainfall_1h_mm: parseFloat(rainfall1h as any),
        rainfall_3h_mm: parseFloat(rainfall3h as any),
        rainfall_6h_mm: parseFloat(rainfall6h as any),
        rainfall_24h_mm: parseFloat(rainfall24h as any),
        antecedent_rainfall_7d_mm: parseFloat(antecedent7d as any),
        soil_moisture_fraction: parseFloat(soilMoisture as any),
        slope_angle_degrees: parseFloat(slopeAngle as any),
        elevation_m: parseFloat(elevation as any),
        terrain_curvature: parseFloat(terrainCurvature as any),
        historical_landslide_density: parseFloat(historicalDensity as any)
      };

      const res = await api.predictLandslide(payload);
      setResult(res);
    } catch (err: any) {
      console.error('Failed to run landslide prediction:', err);
      setError(err.message || 'Error communicating with FastAPI landslide endpoint.');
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
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-rose-950 border border-rose-800 text-rose-400">
              <MountainSnow className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-black font-mono tracking-tight text-white">
              Landslide Susceptibility & Trigger Assessment
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Slope stability analysis combining static geomorphic susceptibility with dynamic precipitation triggering thresholds.
          </p>
        </div>

        {/* Model Pipeline Indicator */}
        <div className="flex items-center gap-2">
          <span className="flex items-center gap-1.5 rounded-lg border border-slate-800 bg-[#141D2E] px-3 py-1.5 font-mono text-xs text-slate-300">
            <Cpu className="h-3.5 w-3.5 text-rose-400" />
            <span>XGBoost Landslide Classifier v2.1</span>
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 ml-1" />
          </span>
        </div>
      </div>

      {/* Preset selector bar */}
      <div className="rounded-xl border border-[#1E293B] bg-[#141D2E] p-3 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2 text-slate-300 font-medium">
          <Sparkles className="h-4 w-4 text-cyan-400" />
          <span>Quick Slope Presets:</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => applyPreset('steep_scarp')}
            className="rounded-lg border border-rose-800/80 bg-rose-950/40 px-3 py-1 text-rose-300 hover:bg-rose-900/60 transition-colors"
          >
            Steep Metamorphic Scarp (44°)
          </button>
          <button
            onClick={() => applyPreset('saturated')}
            className="rounded-lg border border-amber-800/80 bg-amber-950/40 px-3 py-1 text-amber-300 hover:bg-amber-900/60 transition-colors"
          >
            Antecedent Saturated Slope (310mm/7d)
          </button>
          <button
            onClick={() => applyPreset('gentle')}
            className="rounded-lg border border-slate-700 bg-[#0B1120] px-3 py-1 text-slate-300 hover:border-slate-500 hover:text-white transition-colors"
          >
            Gentle Terraced Valley (14°)
          </button>
          <button
            onClick={() => applyPreset('current')}
            className="rounded-lg border border-cyan-800/80 bg-cyan-950/40 px-3 py-1 text-cyan-300 hover:bg-cyan-900/60 transition-colors"
          >
            Current Telemetry
          </button>
        </div>
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Form Controls */}
        <div className="lg:col-span-7 space-y-4">
          <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-5">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <span className="text-sm font-bold text-white flex items-center gap-2">
                <Sliders className="h-4 w-4 text-rose-400" />
                Geotechnical & Precipitation Parameters
              </span>
              <span className="text-[11px] font-mono text-cyan-400">10 Input Features</span>
            </div>

            {/* Target Sector */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">
                Monitored Slope Sector / Mountain Road Link
              </label>
              <select
                value={slopeSector}
                onChange={(e) => setSlopeSector(e.target.value)}
                className="w-full rounded-xl border border-slate-800 bg-[#0B1120] px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
              >
                <option value="Helang - Pipalkoti Dip-Slope Scarp (NH-07)">Helang - Pipalkoti Dip-Slope Scarp (NH-07)</option>
                <option value="Chamoli - Nandaprayag Cut-Slope Fracture Zone">Chamoli - Nandaprayag Cut-Slope Fracture Zone</option>
                <option value="Joshimath Ravigram Talus Accumulation Sector">Joshimath Ravigram Talus Accumulation Sector</option>
                <option value="Pokhari Ridge Pass Bypass (MDR-27)">Pokhari Ridge Pass Bypass (MDR-27)</option>
                <option value="Karnaprayag Highway Bluff">Karnaprayag Highway Bluff</option>
              </select>
            </div>

            {/* Slope Geometry */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                Geomorphology & Terrain Mechanics
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">Slope Angle (°)</label>
                  <input
                    type="number"
                    value={slopeAngle}
                    onChange={(e) => setSlopeAngle(parseFloat(e.target.value) || 0)}
                    min={0}
                    max={90}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Elevation (m ASL)</label>
                  <input
                    type="number"
                    value={elevation}
                    onChange={(e) => setElevation(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">Terrain Curvature</label>
                  <input
                    type="number"
                    step="0.05"
                    value={terrainCurvature}
                    onChange={(e) => setTerrainCurvature(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Precipitation Dynamics */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                Precipitation Trigger & Saturation
              </span>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">1-Hour Rain (mm)</label>
                  <input
                    type="number"
                    value={rainfall1h}
                    onChange={(e) => setRainfall1h(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">6-Hour Rain (mm)</label>
                  <input
                    type="number"
                    value={rainfall6h}
                    onChange={(e) => setRainfall6h(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">24-Hour Rain (mm)</label>
                  <input
                    type="number"
                    value={rainfall24h}
                    onChange={(e) => setRainfall24h(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400">7-Day Antecedent (mm)</label>
                  <input
                    type="number"
                    value={antecedent7d}
                    onChange={(e) => setAntecedent7d(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Geotechnical Conditions */}
            <div className="space-y-3">
              <span className="text-xs font-mono uppercase text-slate-400 tracking-wider">
                Geotechnical & Historical Records
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] text-slate-400">Soil Moisture Fraction (0.0-1.0)</label>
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
                <div>
                  <label className="text-[11px] text-slate-400">Historical Landslide Density (0-1)</label>
                  <input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    value={historicalDensity}
                    onChange={(e) => setHistoricalDensity(parseFloat(e.target.value) || 0)}
                    className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1.5 text-xs text-white font-mono focus:border-cyan-500"
                  />
                </div>
              </div>
            </div>

            {/* Submit Button */}
            <button
              onClick={handleRunAssessment}
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 rounded-xl bg-rose-500 py-3 font-mono text-xs font-bold text-white hover:bg-rose-400 transition-all shadow-lg hover:shadow-rose-500/20 disabled:opacity-50"
            >
              {loading ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  <span>Calculating Slope Stability & Trigger Probability...</span>
                </>
              ) : (
                <>
                  <MountainSnow className="h-4 w-4" />
                  <span>Execute Landslide Risk Assessment</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right Column: Model Output */}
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
                <span className="text-xs font-mono uppercase text-slate-400">Stability Assessment</span>
                <RiskBadge level={result.risk_category} size="md" />
              </div>

              {/* Dual Meters: Trigger Probability vs Static Susceptibility */}
              <div className="grid grid-cols-2 gap-3">
                <div className="rounded-xl border border-[#1E293B] bg-[#0B1120] p-3 text-center">
                  <span className="text-[10px] font-mono uppercase text-slate-400">Trigger Probability</span>
                  <div className="text-3xl font-black font-mono text-rose-400 mt-1">
                    {(result.estimated_probability * 100).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-400">Short-term event</span>
                </div>
                <div className="rounded-xl border border-[#1E293B] bg-[#0B1120] p-3 text-center">
                  <span className="text-[10px] font-mono uppercase text-slate-400">Susceptibility Score</span>
                  <div className="text-3xl font-black font-mono text-amber-400 mt-1">
                    {(result.susceptibility_score * 100).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-400">Inherent terrain index</span>
                </div>
              </div>

              {/* Crucial Scientific Distinction Note */}
              <div className="rounded-xl border border-amber-900/60 bg-amber-950/20 p-3 text-[11px] text-amber-200/90 leading-relaxed">
                <strong>Methodological Distinction:</strong> Susceptibility reflects static terrain geometry (slope, curvature, lithology). Trigger probability reflects dynamic pore-water pressure induced by recent precipitation. A high-susceptibility slope requires a moisture trigger to fail.
              </div>

              {/* Model Interpretation */}
              <div className="rounded-xl border border-rose-900/50 bg-rose-950/20 p-3.5 text-xs text-rose-200 space-y-1">
                <div className="flex items-center gap-1.5 font-bold text-rose-400">
                  <Info className="h-4 w-4" />
                  <span>Model Interpretation</span>
                </div>
                <p className="text-slate-300 leading-relaxed text-[11px]">{result.plain_explanation}</p>
              </div>

              {/* Contributing Features */}
              {result.contributing_features && (
                <div className="space-y-2">
                  <span className="text-xs font-mono uppercase text-slate-400">
                    Contributing Factors (SHAP Feature Importance)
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

              {/* Metadata */}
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
              <MountainSnow className="mx-auto h-10 w-10 text-slate-600" />
              <div className="font-bold text-slate-300">Awaiting Landslide Assessment</div>
              <p className="max-w-xs mx-auto text-[11px] text-slate-400">
                Configure slope angle and moisture triggers, then click &ldquo;Execute Landslide Risk Assessment&rdquo; to query the slope mechanics model.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
