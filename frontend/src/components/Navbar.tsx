import React from 'react';
import {
  MountainSnow,
  CloudRain,
  AlertTriangle,
  RotateCcw,
  RefreshCw,
  Compass,
  Layers,
  Bell,
  Info,
  ShieldCheck,
  Ban
} from 'lucide-react';
import { RiskBadge } from './RiskBadge';

export type NavPage = 'dashboard' | 'hazard_map' | 'evacuation' | 'alerts' | 'about';

interface NavbarProps {
  currentPage: NavPage;
  onSelectPage: (page: NavPage) => void;
  operationalLevel: string;
  dataMode: string;
  lastUpdated: string;
  isSimulating: boolean;
  onRefresh: () => void;
  onSimulateRainfall: () => void;
  onSimulateClosure: () => void;
  onReset: () => void;
  activeAlertsCount: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentPage,
  onSelectPage,
  operationalLevel,
  dataMode,
  lastUpdated,
  isSimulating,
  onRefresh,
  onSimulateRainfall,
  onSimulateClosure,
  onReset,
  activeAlertsCount
}) => {
  const isDemo = dataMode === 'demo';

  return (
    <header className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950/95 backdrop-blur-md">
      {/* Top Banner: System status and data mode banner */}
      <div className="border-b border-slate-900 bg-slate-900/60 px-4 py-1 sm:px-6">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex items-center gap-3">
            <span className="flex items-center gap-1.5 font-mono text-[11px] text-slate-400">
              <span className="h-2 w-2 rounded-full bg-emerald-400"></span>
              API: <strong className="text-slate-200">ONLINE (FastAPI)</strong>
            </span>
            <span className="text-slate-700">|</span>
            <span className="text-[11px] text-slate-400 hidden sm:inline">
              Corridor: <strong className="text-slate-200">Uttarakhand (Chamoli / Alaknanda)</strong>
            </span>
          </div>

          <div className="flex items-center gap-3 font-mono text-[11px]">
            {/* Transparent Data Mode indicator */}
            <div className="flex items-center gap-1.5">
              <span className="text-slate-400">Data Feed:</span>
              <span
                className={`rounded px-2 py-0.5 font-bold uppercase ${
                  isDemo
                    ? 'border border-amber-800/80 bg-amber-950/60 text-amber-300'
                    : 'border border-emerald-800 bg-emerald-950 text-emerald-300'
                }`}
              >
                {dataMode === 'demo' ? 'DEMO MODE (CALIBRATED)' : 'LIVE GOOGLE API'}
              </span>
            </div>

            <span className="text-slate-700">|</span>
            <span className="text-slate-400 hidden md:inline">Updated: {lastUpdated}</span>
          </div>
        </div>
      </div>

      {/* Main Navigation Bar */}
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        {/* Brand & Subtitle */}
        <div
          onClick={() => onSelectPage('dashboard')}
          className="flex cursor-pointer items-center gap-3 transition-opacity hover:opacity-90"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-500/40 bg-cyan-950/60 text-cyan-400 shadow-[0_0_15px_rgba(6,182,212,0.25)]">
            <MountainSnow className="h-6 w-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-base font-black tracking-tight text-white sm:text-lg">
                HimaRakshak
              </span>
              <span className="rounded bg-cyan-950 px-1.5 py-0.5 font-mono text-[10px] font-bold text-cyan-400 border border-cyan-800">
                SIH 2026
              </span>
            </div>
            <p className="text-[11px] text-slate-400 hidden sm:block">
              AI-Powered Multi-Hazard Early Warning & Dynamic Evacuation System
            </p>
          </div>
        </div>

        {/* Navigation Page Tabs */}
        <nav className="hidden lg:flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-900/60 p-1">
          <button
            onClick={() => onSelectPage('dashboard')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
              currentPage === 'dashboard'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-300 hover:bg-slate-800 hover:text-white'
            }`}
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Dashboard</span>
          </button>

          <button
            onClick={() => onSelectPage('hazard_map')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
              currentPage === 'hazard_map'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-300 hover:bg-slate-800 hover:text-white'
            }`}
          >
            <Layers className="h-3.5 w-3.5" />
            <span>GIS Map</span>
          </button>

          <button
            onClick={() => onSelectPage('evacuation')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
              currentPage === 'evacuation'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-300 hover:bg-slate-800 hover:text-white'
            }`}
          >
            <Compass className="h-3.5 w-3.5" />
            <span>Evacuation Planner</span>
          </button>

          <button
            onClick={() => onSelectPage('alerts')}
            className={`relative flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
              currentPage === 'alerts'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-300 hover:bg-slate-800 hover:text-white'
            }`}
          >
            <Bell className="h-3.5 w-3.5" />
            <span>Alerts Desk</span>
            {activeAlertsCount > 0 && (
              <span className="flex h-4 w-4 items-center justify-center rounded-full bg-rose-600 text-[9px] font-bold text-white">
                {activeAlertsCount}
              </span>
            )}
          </button>

          <button
            onClick={() => onSelectPage('about')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
              currentPage === 'about'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-300 hover:bg-slate-800 hover:text-white'
            }`}
          >
            <Info className="h-3.5 w-3.5" />
            <span>About</span>
          </button>
        </nav>

        {/* Operational Status & Quick Actions */}
        <div className="flex items-center gap-2">
          {/* Overall Operational Level Badge */}
          <div className="hidden sm:flex items-center gap-2">
            <span className="text-[11px] font-mono text-slate-400">STATUS:</span>
            <RiskBadge level={operationalLevel} size="md" />
          </div>

          {/* Quick Simulation Actions Button Group */}
          <div className="flex items-center gap-1.5">
            <button
              onClick={onSimulateRainfall}
              title="Trigger Heavy Cloudburst Scenario (End-to-End Simulation)"
              className="inline-flex items-center gap-1 rounded-lg border border-rose-700/80 bg-rose-950/80 px-2.5 py-1.5 text-xs font-bold text-rose-200 shadow hover:bg-rose-900 transition-colors"
            >
              <CloudRain className="h-3.5 w-3.5 text-rose-400" />
              <span className="hidden sm:inline">Simulate Cloudburst</span>
            </button>

            <button
              onClick={onSimulateClosure}
              title="Simulate Road Closure across NH-07 canyon road"
              className="inline-flex items-center gap-1 rounded-lg border border-amber-700/80 bg-amber-950/80 px-2.5 py-1.5 text-xs font-bold text-amber-200 shadow hover:bg-amber-900 transition-colors"
            >
              <Ban className="h-3.5 w-3.5 text-amber-400" />
              <span className="hidden sm:inline">Simulate Closure</span>
            </button>

            <button
              onClick={onReset}
              title="Reset All Simulations back to normal baseline"
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-semibold text-slate-300 shadow hover:bg-slate-700 transition-colors"
            >
              <RotateCcw className="h-3.5 w-3.5 text-slate-400" />
              <span className="hidden md:inline">Reset</span>
            </button>

            <button
              onClick={onRefresh}
              title="Refresh telemetry"
              className="rounded-lg border border-slate-700 bg-slate-800 p-1.5 text-slate-300 hover:bg-slate-700"
            >
              <RefreshCw className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Page Navigation Bar */}
      <div className="flex lg:hidden overflow-x-auto border-t border-slate-800/60 px-4 py-2 gap-2 text-xs">
        <button
          onClick={() => onSelectPage('dashboard')}
          className={`rounded-lg px-2.5 py-1 whitespace-nowrap font-medium ${
            currentPage === 'dashboard' ? 'bg-cyan-600 text-white' : 'text-slate-300 bg-slate-900'
          }`}
        >
          Dashboard
        </button>
        <button
          onClick={() => onSelectPage('hazard_map')}
          className={`rounded-lg px-2.5 py-1 whitespace-nowrap font-medium ${
            currentPage === 'hazard_map' ? 'bg-cyan-600 text-white' : 'text-slate-300 bg-slate-900'
          }`}
        >
          GIS Map
        </button>
        <button
          onClick={() => onSelectPage('evacuation')}
          className={`rounded-lg px-2.5 py-1 whitespace-nowrap font-medium ${
            currentPage === 'evacuation' ? 'bg-cyan-600 text-white' : 'text-slate-300 bg-slate-900'
          }`}
        >
          Evacuation Planner
        </button>
        <button
          onClick={() => onSelectPage('alerts')}
          className={`rounded-lg px-2.5 py-1 whitespace-nowrap font-medium ${
            currentPage === 'alerts' ? 'bg-cyan-600 text-white' : 'text-slate-300 bg-slate-900'
          }`}
        >
          Alerts ({activeAlertsCount})
        </button>
        <button
          onClick={() => onSelectPage('about')}
          className={`rounded-lg px-2.5 py-1 whitespace-nowrap font-medium ${
            currentPage === 'about' ? 'bg-cyan-600 text-white' : 'text-slate-300 bg-slate-900'
          }`}
        >
          About
        </button>
      </div>
    </header>
  );
};
