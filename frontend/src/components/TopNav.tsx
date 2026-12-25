import React, { useState } from 'react';
import {
  Menu,
  RotateCcw,
  RefreshCw,
  Bell,
  CloudRain,
  Ban,
  Activity,
  CheckCircle2,
  AlertTriangle,
  Radio,
  MapPin,
  ExternalLink,
  ChevronDown,
  X
} from 'lucide-react';
import { NavPage } from './Sidebar';

interface TopNavProps {
  onToggleMobileSidebar: () => void;
  selectedRegion: string;
  onSelectRegion?: (region: string) => void;
  dataMode: string;
  lastUpdated: string;
  operationalLevel: string;
  isSimulating: boolean;
  onRefresh: () => void;
  onSimulateRainfall: () => void;
  onSimulateClosure: () => void;
  onReset: () => void;
  activeAlerts: any[];
  onNavigate: (page: NavPage) => void;
  onUpdateAlertStatus?: (alertId: string, status: string) => void;
}

export const TopNav: React.FC<TopNavProps> = ({
  onToggleMobileSidebar,
  selectedRegion,
  onSelectRegion,
  dataMode,
  lastUpdated,
  operationalLevel,
  isSimulating,
  onRefresh,
  onSimulateRainfall,
  onSimulateClosure,
  onReset,
  activeAlerts,
  onNavigate,
  onUpdateAlertStatus
}) => {
  const isDemo = dataMode === 'demo';
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [regionMenuOpen, setRegionMenuOpen] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const handleRefreshClick = async () => {
    setIsRefreshing(true);
    await onRefresh();
    setTimeout(() => setIsRefreshing(false), 500);
  };

  const regions = [
    { id: 'chamoli', name: 'Chamoli - Alaknanda Basin', state: 'Uttarakhand', status: 'ACTIVE_TELEMETRY' },
    { id: 'rudraprayag', name: 'Rudraprayag - Mandakini Valley', state: 'Uttarakhand', status: 'CONFIGURED' },
    { id: 'uttarkashi', name: 'Uttarkashi - Bhagirathi Gorge', state: 'Uttarakhand', status: 'CONFIGURED' }
  ];

  return (
    <header className="sticky top-0 z-[1100] border-b border-[#1E293B] bg-[#0B1120]/95 backdrop-blur-md">
      {/* Top micro-bar: Connectivity and Operational Telemetry */}
      <div className="border-b border-[#1E293B]/70 bg-[#070C18]/90 px-4 py-1 text-xs">
        <div className="mx-auto flex flex-wrap items-center justify-between gap-2">
          {/* Connectivity Status Dots */}
          <div className="flex items-center gap-3 font-mono text-[11px] text-slate-400">
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>FastAPI: <strong className="text-slate-200">CONNECTED</strong></span>
            </span>
            <span className="text-slate-700">|</span>
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-cyan-400" />
              <span>ML Models: <strong className="text-slate-200">READY (XGBoost v2.1)</strong></span>
            </span>
            <span className="text-slate-700 hidden sm:inline">|</span>
            <span className="hidden sm:flex items-center gap-1.5 text-slate-400">
              <span>Weather API:</span>
              <strong className={isDemo ? 'text-amber-400' : 'text-emerald-400'}>
                {isDemo ? 'DEMO ARCHIVE' : 'OPEN-METEO LIVE'}
              </strong>
            </span>
          </div>

          {/* Right side micro metrics */}
          <div className="flex items-center gap-3 font-mono text-[11px]">
            {/* Prominent LIVE DATA / DEMO MODE badge */}
            <div className="flex items-center gap-1.5">
              <span className="text-slate-400 hidden md:inline">Feed Mode:</span>
              <span
                className={`rounded-md px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase border shadow-sm ${
                  isDemo
                    ? 'border-amber-600/70 bg-amber-950/80 text-amber-300'
                    : 'border-emerald-600/70 bg-emerald-950/80 text-emerald-300'
                }`}
              >
                {isDemo ? 'DEMO MODE (CALIBRATED)' : 'LIVE DATA FEED'}
              </span>
            </div>

            <span className="text-slate-700">|</span>
            <div className="flex items-center gap-1.5 text-slate-400">
              <span className="hidden md:inline">Last Update:</span>
              <span className="text-slate-200">{lastUpdated}</span>
              <button
                onClick={handleRefreshClick}
                title="Refresh telemetry"
                className="rounded p-1 text-slate-400 hover:bg-[#141D2E] hover:text-cyan-400 transition-colors"
              >
                <RefreshCw className={`h-3 w-3 ${isRefreshing ? 'animate-spin text-cyan-400' : ''}`} />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Top Navigation Row */}
      <div className="mx-auto flex items-center justify-between px-4 py-2.5">
        {/* Left: Mobile hamburger & Region Selector */}
        <div className="flex items-center gap-3">
          <button
            onClick={onToggleMobileSidebar}
            className="rounded-lg p-2 text-slate-400 hover:bg-[#141D2E] hover:text-white lg:hidden"
            aria-label="Toggle navigation menu"
          >
            <Menu className="h-5 w-5" />
          </button>

          {/* Region Selector Pill */}
          <div className="relative">
            <button
              onClick={() => setRegionMenuOpen(!regionMenuOpen)}
              className="flex items-center gap-2 rounded-xl border border-[#1E293B] bg-[#141D2E] px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-500/50 hover:bg-[#1E293B] transition-colors"
            >
              <MapPin className="h-3.5 w-3.5 text-cyan-400" />
              <div className="flex flex-col text-left">
                <span className="text-[10px] uppercase font-mono text-slate-400">Monitoring Sector</span>
                <span className="font-bold text-white text-xs truncate max-w-[200px] sm:max-w-none">
                  {selectedRegion}
                </span>
              </div>
              <ChevronDown className="h-3.5 w-3.5 text-slate-400 ml-1" />
            </button>

            {/* Region Dropdown Menu */}
            {regionMenuOpen && (
              <div className="absolute top-full left-0 mt-1.5 w-72 rounded-xl border border-[#1E293B] bg-[#141D2E] p-2 shadow-2xl z-50">
                <div className="px-2 py-1 text-[10px] font-mono text-slate-400 uppercase tracking-wider">
                  Supported Himalayan Basins
                </div>
                {regions.map((reg) => (
                  <button
                    key={reg.id}
                    onClick={() => {
                      if (onSelectRegion) onSelectRegion(reg.name);
                      setRegionMenuOpen(false);
                    }}
                    className="flex w-full items-center justify-between rounded-lg p-2 text-left text-xs hover:bg-[#0B1120] transition-colors"
                  >
                    <div>
                      <div className="font-bold text-slate-200">{reg.name}</div>
                      <div className="text-[10px] text-slate-400">{reg.state}</div>
                    </div>
                    <span
                      className={`text-[9px] font-mono px-1.5 py-0.5 rounded ${
                        reg.status === 'ACTIVE_TELEMETRY'
                          ? 'bg-cyan-950 text-cyan-300 border border-cyan-800'
                          : 'bg-slate-800 text-slate-400'
                      }`}
                    >
                      {reg.status}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right: Quick Hackathon Demo Triggers & Notification Bell */}
        <div className="flex items-center gap-2">
          {/* Quick Simulation Action Buttons */}
          <div className="hidden md:flex items-center gap-1.5 bg-[#141D2E] p-1 rounded-xl border border-[#1E293B]">
            <button
              onClick={onSimulateRainfall}
              disabled={isSimulating}
              title="Inject severe 68mm/h cloudburst and +2.8m river stage surge"
              className="inline-flex items-center gap-1.5 rounded-lg bg-sky-950/70 border border-sky-800/80 px-2.5 py-1 text-[11px] font-semibold text-sky-200 hover:bg-sky-900/90 transition-all disabled:opacity-50"
            >
              <CloudRain className="h-3.5 w-3.5 text-sky-400" />
              <span>Simulate Cloudburst</span>
            </button>

            <button
              onClick={onSimulateClosure}
              disabled={isSimulating}
              title="Block NH-07 Chamoli-Nandaprayag corridor to demonstrate dynamic recalculation"
              className="inline-flex items-center gap-1.5 rounded-lg bg-rose-950/70 border border-rose-800/80 px-2.5 py-1 text-[11px] font-semibold text-rose-200 hover:bg-rose-900/90 transition-all disabled:opacity-50"
            >
              <Ban className="h-3.5 w-3.5 text-rose-400" />
              <span>Simulate Road Block</span>
            </button>

            <button
              onClick={onReset}
              disabled={isSimulating}
              title="Reset all simulated rain, road closures, and draft alerts"
              className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-[11px] font-semibold text-slate-300 hover:bg-[#0B1120] hover:text-white transition-all disabled:opacity-50"
            >
              <RotateCcw className="h-3.5 w-3.5 text-slate-400" />
              <span>Reset</span>
            </button>
          </div>

          {/* Notifications Dropdown */}
          <div className="relative">
            <button
              onClick={() => setNotificationsOpen(!notificationsOpen)}
              className="relative rounded-xl border border-[#1E293B] bg-[#141D2E] p-2 text-slate-300 hover:border-cyan-500/50 hover:bg-[#1E293B] hover:text-white transition-colors"
              title="View active notifications"
            >
              <Bell className="h-4 w-4" />
              {activeAlerts.length > 0 && (
                <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-rose-500 text-[10px] font-bold text-white shadow-sm">
                  {activeAlerts.length}
                </span>
              )}
            </button>

            {/* Notifications Modal/Dropdown */}
            {notificationsOpen && (
              <div className="absolute top-full right-0 mt-2 w-80 sm:w-96 rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-2xl z-50">
                <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
                  <div className="flex items-center gap-2">
                    <Bell className="h-4 w-4 text-cyan-400" />
                    <span className="font-bold text-white text-sm">Notifications & Alerts</span>
                    <span className="rounded-full bg-rose-950 px-2 py-0.5 text-[10px] font-bold text-rose-300 border border-rose-800">
                      {activeAlerts.length} Active
                    </span>
                  </div>
                  <button
                    onClick={() => setNotificationsOpen(false)}
                    className="rounded p-1 text-slate-400 hover:text-white"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>

                <div className="mt-3 max-h-72 overflow-y-auto space-y-2">
                  {activeAlerts.length === 0 ? (
                    <div className="p-4 text-center text-xs text-slate-400">
                      No active alerts. Catchment baseline conditions normal.
                    </div>
                  ) : (
                    activeAlerts.map((alert) => (
                      <div
                        key={alert.alert_id}
                        className="rounded-xl border border-slate-800 bg-[#0B1120] p-3 text-xs space-y-1.5"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-mono text-[10px] font-bold text-cyan-400">
                            {alert.hazard_type}
                          </span>
                          <span
                            className={`rounded px-1.5 py-0.5 text-[9px] font-bold uppercase ${
                              alert.risk_category === 'CRITICAL'
                                ? 'bg-rose-950 text-rose-300 border border-rose-800'
                                : 'bg-amber-950 text-amber-300 border border-amber-800'
                            }`}
                          >
                            {alert.risk_category}
                          </span>
                        </div>
                        <p className="font-medium text-slate-200 text-xs">{alert.reason}</p>
                        <div className="flex items-center justify-between text-[10px] text-slate-400 pt-1">
                          <span>{alert.geographic_area}</span>
                          <button
                            onClick={() => {
                              onNavigate('alerts');
                              setNotificationsOpen(false);
                            }}
                            className="text-cyan-400 hover:underline font-bold"
                          >
                            Manage →
                          </button>
                        </div>
                      </div>
                    ))
                  )}
                </div>

                <div className="mt-3 border-t border-[#1E293B] pt-2 text-center">
                  <button
                    onClick={() => {
                      onNavigate('alerts');
                      setNotificationsOpen(false);
                    }}
                    className="w-full rounded-lg bg-[#0B1120] py-1.5 text-xs font-bold text-cyan-400 hover:bg-[#1E293B] transition-colors"
                  >
                    Open Full Alerts Centre
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
