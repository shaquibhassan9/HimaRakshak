import React, { useState } from 'react';
import {
  Droplets,
  Mountain,
  CloudRain,
  Bell,
  Users,
  AlertTriangle,
  Compass,
  Layers,
  ArrowRight,
  Shield,
  Activity,
  Sliders,
  Send,
  Waves,
  MountainSnow,
  MapPin,
  ExternalLink
} from 'lucide-react';
import { MetricCard } from '../components/MetricCard';
import { RiskBadge } from '../components/RiskBadge';
import { HazardMap } from '../components/HazardMap';
import { RiskChart } from '../components/RiskChart';
import { AlertPanel } from '../components/AlertPanel';
import { NavPage } from '../components/Sidebar';

interface DashboardProps {
  assessment: any;
  weather: any;
  mapData: any;
  districtRisks?: any;
  exposure: any;
  alerts: any[];
  onNavigate: (page: NavPage) => void;
  onSimulateRainfall: () => void;
  onSimulateClosure: () => void;
  onReset: () => void;
  onUpdateAlertStatus: (alertId: string, status: string) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  assessment,
  weather,
  mapData,
  districtRisks,
  exposure,
  alerts,
  onNavigate,
  onSimulateRainfall,
  onSimulateClosure,
  onReset,
  onUpdateAlertStatus
}) => {
  const floodRisk = assessment?.flood_risk;
  const landslideRisk = assessment?.landslide_risk;
  const accumulations = weather?.rainfall_accumulations || {};
  const currentObs = weather?.current || {};

  return (
    <div className="space-y-6 pb-12">
      {/* Top Threat Headline Banner */}
      <div
        className={`rounded-2xl border p-4 backdrop-blur-sm transition-all shadow-md ${
          assessment?.operational_level === 'CRITICAL'
            ? 'border-rose-600 bg-rose-950/80 shadow-[0_0_20px_rgba(239,68,68,0.3)]'
            : assessment?.operational_level === 'WARNING'
            ? 'border-amber-600 bg-amber-950/70 shadow-[0_0_15px_rgba(245,158,11,0.2)]'
            : assessment?.operational_level === 'WATCH'
            ? 'border-yellow-600/70 bg-yellow-950/50'
            : 'border-[#1E293B] bg-[#141D2E]'
        }`}
      >
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <RiskBadge level={assessment?.operational_level || 'NORMAL'} size="lg" />
            <div>
              <h2 className="font-bold text-white text-base sm:text-lg tracking-tight">
                {assessment?.headline || 'Environmental Conditions Within Normal Baselines'}
              </h2>
              <p className="text-xs text-slate-300 mt-0.5">
                Alaknanda & Mandakini Catchments • Decision-Support Multi-Hazard Telemetry
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => onNavigate('evacuation')}
              className="inline-flex items-center gap-1.5 rounded-xl bg-cyan-500 px-3 py-1.5 text-xs font-bold text-slate-950 hover:bg-cyan-400 shadow transition-colors"
            >
              <Compass className="h-3.5 w-3.5" />
              <span>Evac Planner</span>
            </button>
            <button
              onClick={() => onNavigate('map')}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-[#0B1120] px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-[#1E293B] transition-colors"
            >
              <Layers className="h-3.5 w-3.5" />
              <span>Full GIS Map</span>
            </button>
          </div>
        </div>
      </div>

      {/* Primary Telemetry Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <MetricCard
          title="Flash-Flood Risk"
          value={
            floodRisk ? `${Math.round(floodRisk.estimated_probability * 100)}%` : '8%'
          }
          riskCategory={floodRisk?.risk_category || 'Low'}
          icon={Droplets}
          iconColor="text-sky-400"
          dataMode={weather?.data_mode || 'demo'}
          subtitle="Model probability"
        />

        <MetricCard
          title="Landslide Risk"
          value={
            landslideRisk ? `${Math.round(landslideRisk.estimated_probability * 100)}%` : '5%'
          }
          riskCategory={landslideRisk?.risk_category || 'Low'}
          icon={Mountain}
          iconColor="text-rose-400"
          dataMode={weather?.data_mode || 'demo'}
          subtitle="Trigger probability"
        />

        <MetricCard
          title="Rainfall (6-Hour)"
          value={accumulations.rainfall_6h_mm ?? 24.8}
          unit="mm"
          icon={CloudRain}
          iconColor="text-cyan-400"
          dataMode={weather?.data_mode || 'demo'}
          subtitle={`Current rate: ${accumulations.rainfall_1h_mm ?? 6.5} mm/h`}
        />

        <MetricCard
          title="Active Warnings"
          value={alerts.length}
          icon={Bell}
          iconColor="text-amber-400"
          dataMode={weather?.data_mode || 'demo'}
          subtitle="Disaster advisories"
        />

        <MetricCard
          title="Exposed Population"
          value={exposure?.total_population_exposed?.toLocaleString() || '18,500'}
          unit="people"
          icon={Users}
          iconColor="text-emerald-400"
          dataMode="demo"
          subtitle={`${exposure?.exposed_villages_count || 4} monitored towns`}
        />
      </div>

      {/* Main Grid: Interactive Map + AI Predictions Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column (7 cols): Interactive Map Preview */}
        <div className="lg:col-span-7 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Layers className="h-4 w-4 text-cyan-400" />
              <h3 className="font-bold text-white text-sm">
                Catchment Hazard GIS Telemetry
              </h3>
            </div>
            <button
              onClick={() => onNavigate('map')}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold inline-flex items-center gap-1 transition-colors"
            >
              <span>Expand Map</span>
              <ArrowRight className="h-3 w-3" />
            </button>
          </div>

          <HazardMap
            operationalLevel={assessment?.operational_level}
            mapData={mapData}
            districtRisks={districtRisks}
            isFullHeight={false}
          />

          {/* Precipitation & SHAP Importance Chart */}
          <RiskChart
            rainfallAccumulations={accumulations}
            contributingFeatures={floodRisk?.contributing_features}
          />
        </div>

        {/* Right Column (5 cols): AI Model Explanation & Alerts */}
        <div className="lg:col-span-5 space-y-6">
          {/* Dual AI Hazard Model Card */}
          <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-lg">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-2">
              <div className="flex items-center gap-2">
                <Activity className="h-4 w-4 text-cyan-400" />
                <h3 className="font-bold text-white text-sm">AI Hazard Assessment Engine</h3>
              </div>
              <span className="text-[10px] font-mono text-cyan-400 border border-cyan-800/80 bg-cyan-950/60 px-2 py-0.5 rounded">
                XGBoost + SHAP
              </span>
            </div>

            {/* Flood Explanation Box */}
            <div className="mt-3 rounded-xl border border-slate-800 bg-[#0B1120] p-3 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-sky-300 flex items-center gap-1.5">
                  <Waves className="h-3.5 w-3.5 text-sky-400" />
                  Flash-Flood Predictor
                </span>
                <RiskBadge level={floodRisk?.risk_category || 'Low'} size="sm" />
              </div>
              <p className="text-xs text-slate-300 leading-relaxed text-[11px]">
                {floodRisk?.plain_explanation ||
                  'Hydrological discharge within safe retention capacities.'}
              </p>
              {floodRisk?.contributing_features && (
                <div className="space-y-1 pt-1.5 border-t border-slate-800">
                  <div className="text-[10px] font-mono font-bold text-slate-400 uppercase">
                    Key Model Drivers (SHAP):
                  </div>
                  {floodRisk.contributing_features.slice(0, 3).map((feat: any, idx: number) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between text-[11px] font-mono text-slate-300"
                    >
                      <span className="truncate">{feat.label}:</span>
                      <span className="text-sky-400 font-bold">{feat.value}</span>
                    </div>
                  ))}
                </div>
              )}
              <div className="pt-1 text-right">
                <button
                  onClick={() => onNavigate('flood')}
                  className="text-[11px] font-mono font-bold text-cyan-400 hover:underline inline-flex items-center gap-1"
                >
                  <span>Open Flood Predictor</span>
                  <ArrowRight className="h-3 w-3" />
                </button>
              </div>
            </div>

            {/* Landslide Explanation Box */}
            <div className="mt-3 rounded-xl border border-slate-800 bg-[#0B1120] p-3 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-rose-300 flex items-center gap-1.5">
                  <MountainSnow className="h-3.5 w-3.5 text-rose-400" />
                  Landslide Risk Model
                </span>
                <RiskBadge level={landslideRisk?.risk_category || 'Low'} size="sm" />
              </div>
              <p className="text-xs text-slate-300 leading-relaxed text-[11px]">
                {landslideRisk?.plain_explanation ||
                  'Slope pore pressure stabilized below shear failure limits.'}
              </p>
              {landslideRisk?.contributing_features && (
                <div className="space-y-1 pt-1.5 border-t border-slate-800">
                  <div className="text-[10px] font-mono font-bold text-slate-400 uppercase">
                    Key Slope Drivers (SHAP):
                  </div>
                  {landslideRisk.contributing_features.slice(0, 3).map((feat: any, idx: number) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between text-[11px] font-mono text-slate-300"
                    >
                      <span className="truncate">{feat.label}:</span>
                      <span className="text-rose-400 font-bold">{feat.value}</span>
                    </div>
                  ))}
                </div>
              )}
              <div className="pt-1 text-right">
                <button
                  onClick={() => onNavigate('landslide')}
                  className="text-[11px] font-mono font-bold text-rose-400 hover:underline inline-flex items-center gap-1"
                >
                  <span>Open Landslide Model</span>
                  <ArrowRight className="h-3 w-3" />
                </button>
              </div>
            </div>

            <div className="mt-2 text-[10px] text-slate-500 font-mono">
              Note: Decision-support prototype. Ground verification required prior to public orders.
            </div>
          </div>

          {/* Active Advisories Panel */}
          <AlertPanel alerts={alerts} onUpdateStatus={onUpdateAlertStatus} maxDisplay={3} />
        </div>
      </div>
    </div>
  );
};
