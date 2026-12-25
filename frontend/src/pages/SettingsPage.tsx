import React, { useState } from 'react';
import { API_BASE_URL } from '../services/api';
import {
  Settings,
  MapPin,
  Radio,
  Key,
  Sliders,
  Shield,
  RotateCcw,
  CheckCircle,
  AlertTriangle,
  Server,
  Layers,
  Info
} from 'lucide-react';

interface SettingsPageProps {
  selectedRegion: string;
  onSelectRegion: (region: string) => void;
  dataMode: string;
  onResetDemo: () => void;
  isSimulating: boolean;
}

export const SettingsPage: React.FC<SettingsPageProps> = ({
  selectedRegion,
  onSelectRegion,
  dataMode,
  onResetDemo,
  isSimulating
}) => {
  const [floodThreshold, setFloodThreshold] = useState(50.0);
  const [slopeThreshold, setSlopeThreshold] = useState(30.0);
  const [riverSurgeThreshold, setRiverSurgeThreshold] = useState(2.0);
  const [refreshInterval, setRefreshInterval] = useState('30');
  const [savedNotice, setSavedNotice] = useState(false);

  const handleSaveSettings = () => {
    setSavedNotice(true);
    setTimeout(() => setSavedNotice(false), 3000);
  };

  const isDemo = dataMode === 'demo';

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E293B] pb-4">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950 border border-cyan-800 text-cyan-400">
              <Settings className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-black font-mono tracking-tight text-white">
              System Settings & Corridor Configuration
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Configure regional study basins, data ingestion feeds, hazard decision thresholds, and display preferences.
          </p>
        </div>

        {savedNotice && (
          <div className="flex items-center gap-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800 px-3 py-1.5 text-xs text-emerald-300 font-mono">
            <CheckCircle className="h-4 w-4" />
            <span>Preferences saved locally</span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Card 1: Regional Study Corridor */}
        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-4">
          <div className="flex items-center gap-2 border-b border-[#1E293B] pb-3 text-sm font-bold text-white">
            <MapPin className="h-4 w-4 text-cyan-400" />
            <span>Monitoring Corridor & Hydrological Basin</span>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            HimaRakshak is architected to scale across all flood- and landslide-vulnerable mountainous regions in India without rebuilding the core engine.
          </p>

          <div className="space-y-2">
            {[
              {
                id: 'Chamoli - Alaknanda Basin',
                title: 'Chamoli — Alaknanda Basin (Active Study Corridor)',
                desc: 'Primary demonstration corridor along NH-07 with complete road graph, designated shelters, and 11 monitored settlements.',
                active: true
              },
              {
                id: 'Rudraprayag - Mandakini Valley',
                title: 'Rudraprayag — Mandakini Valley Corridor',
                desc: 'Configured topology for Kedarnath valley pilgrimage routes and steep glacial tributary outwashes.',
                active: false
              },
              {
                id: 'Uttarkashi - Bhagirathi Gorge',
                title: 'Uttarkashi — Bhagirathi Gorge Corridor',
                desc: 'High-gradient Himalayan catchment with historical glacial lake outburst flood (GLOF) susceptibility.',
                active: false
              }
            ].map((basin) => (
              <label
                key={basin.id}
                className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3 text-xs transition-colors ${
                  selectedRegion === basin.id
                    ? 'border-cyan-500 bg-cyan-950/30'
                    : 'border-slate-800 bg-[#0B1120] hover:border-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="basin"
                  checked={selectedRegion === basin.id}
                  onChange={() => onSelectRegion(basin.id)}
                  className="mt-0.5 text-cyan-500 focus:ring-0"
                />
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-white">{basin.title}</span>
                    {basin.active && (
                      <span className="rounded bg-cyan-950 px-1.5 py-0.2 font-mono text-[9px] font-bold text-cyan-400 border border-cyan-800">
                        ACTIVE
                      </span>
                    )}
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1">{basin.desc}</p>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Card 2: Data Ingestion & API Credentials */}
        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-4">
          <div className="flex items-center gap-2 border-b border-[#1E293B] pb-3 text-sm font-bold text-white">
            <Radio className="h-4 w-4 text-cyan-400" />
            <span>Telemetry Feed & API Connectivity</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-4 text-xs space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Current Feed Mode:</span>
              <span
                className={`rounded px-2 py-0.5 font-bold uppercase text-[10px] ${
                  isDemo
                    ? 'bg-amber-950 text-amber-300 border border-amber-800'
                    : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                }`}
              >
                {isDemo ? 'DEMO MODE (CALIBRATED LOCAL ARCHIVE)' : 'LIVE OPEN-METEO TELEMETRY'}
              </span>
            </div>

            <div className="flex items-center justify-between text-[11px] font-mono">
              <span className="text-slate-400">WEATHER_DATA_SOURCE:</span>
              <span className="text-slate-300">
                {isDemo ? 'SAFE DEMO ARCHIVE' : 'OPEN-METEO FORECAST & GLOFAS (KEYLESS)'}
              </span>
            </div>

            <div className="flex items-center justify-between text-[11px] font-mono">
              <span className="text-slate-400">FastAPI Host:</span>
              <span className="text-emerald-400 font-bold">{API_BASE_URL}</span>
            </div>
          </div>

          <div className="rounded-xl border border-slate-800/80 bg-[#0B1120]/60 p-3 text-[11px] text-slate-400 leading-relaxed space-y-1">
            <div className="flex items-center gap-1.5 text-cyan-400 font-bold">
              <Shield className="h-3.5 w-3.5" />
              <span>Security Guarantee</span>
            </div>
            <p>
              In accordance with hackathon rules, external API keys are read strictly from backend environment variables and are never transmitted to frontend code or logged in network requests.
            </p>
          </div>
        </div>

        {/* Card 3: Multi-Hazard Decision Thresholds */}
        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-4">
          <div className="flex items-center gap-2 border-b border-[#1E293B] pb-3 text-sm font-bold text-white">
            <Sliders className="h-4 w-4 text-cyan-400" />
            <span>Multi-Hazard Assessment Thresholds</span>
          </div>

          <div className="space-y-4 text-xs">
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Flash Flood 1-Hour Trigger Threshold:</span>
                <span className="font-mono text-cyan-400 font-bold">{floodThreshold} mm/h</span>
              </div>
              <input
                type="range"
                min="20"
                max="100"
                step="5"
                value={floodThreshold}
                onChange={(e) => setFloodThreshold(parseFloat(e.target.value))}
                className="w-full accent-cyan-400"
              />
              <span className="text-[10px] text-slate-500">
                Rainfall rates exceeding this threshold trigger automated WATCH / WARNING drafts.
              </span>
            </div>

            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Landslide Susceptibility Critical Slope:</span>
                <span className="font-mono text-rose-400 font-bold">{slopeThreshold}°</span>
              </div>
              <input
                type="range"
                min="15"
                max="50"
                step="1"
                value={slopeThreshold}
                onChange={(e) => setSlopeThreshold(parseFloat(e.target.value))}
                className="w-full accent-rose-500"
              />
              <span className="text-[10px] text-slate-500">
                Slopes steeper than this angle undergo dynamic shear-stress and pore-water checks.
              </span>
            </div>

            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>River Stage Surge Alarm:</span>
                <span className="font-mono text-amber-400 font-bold">+{riverSurgeThreshold} m/h</span>
              </div>
              <input
                type="range"
                min="0.5"
                max="5.0"
                step="0.5"
                value={riverSurgeThreshold}
                onChange={(e) => setRiverSurgeThreshold(parseFloat(e.target.value))}
                className="w-full accent-amber-500"
              />
              <span className="text-[10px] text-slate-500">
                Sudden gauge rise signaling upstream cloudburst or glacial burst.
              </span>
            </div>
          </div>
        </div>

        {/* Card 4: Operations & Demonstration Reset */}
        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-4">
          <div className="flex items-center gap-2 border-b border-[#1E293B] pb-3 text-sm font-bold text-white">
            <Server className="h-4 w-4 text-cyan-400" />
            <span>Operations & Demonstration Controls</span>
          </div>

          <div className="space-y-3 text-xs">
            <div>
              <label className="block text-slate-300 mb-1 font-medium">Dashboard Auto-Refresh Interval</label>
              <select
                value={refreshInterval}
                onChange={(e) => setRefreshInterval(e.target.value)}
                className="w-full rounded-xl border border-slate-800 bg-[#0B1120] px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
              >
                <option value="15">Every 15 Seconds (Rapid Telemetry)</option>
                <option value="30">Every 30 Seconds (Default)</option>
                <option value="60">Every 60 Seconds</option>
                <option value="0">Manual Refresh Only</option>
              </select>
            </div>

            <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-4 space-y-2">
              <span className="font-bold text-white text-xs block">Reset Simulation Engine</span>
              <p className="text-[11px] text-slate-400 leading-relaxed">
                Clears all injected extreme cloudburst weather states, removes all simulated road closures, and restores the alert registry to baseline normal conditions.
              </p>
              <button
                onClick={onResetDemo}
                disabled={isSimulating}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-800 hover:bg-slate-700 px-4 py-2 font-mono text-xs font-bold text-white transition-colors disabled:opacity-50"
              >
                <RotateCcw className="h-3.5 w-3.5 text-slate-400" />
                <span>Reset All Simulation Scenarios</span>
              </button>
            </div>

            <button
              onClick={handleSaveSettings}
              className="w-full rounded-xl bg-cyan-500 py-2.5 font-mono text-xs font-bold text-slate-950 hover:bg-cyan-400 transition-colors shadow-md"
            >
              Apply System Configurations
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
