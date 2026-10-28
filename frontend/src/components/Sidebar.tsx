import React from 'react';
import {
  LayoutDashboard,
  Map,
  Waves,
  MountainSnow,
  Compass,
  Bell,
  Users,
  Database,
  Settings,
  ChevronLeft,
  ChevronRight,
  Shield,
  Activity,
  Radio,
  ExternalLink,
  X
} from 'lucide-react';

export type NavPage =
  | 'overview'
  | 'map'
  | 'flood'
  | 'landslide'
  | 'evacuation'
  | 'alerts'
  | 'exposure'
  | 'models'
  | 'settings';

interface SidebarProps {
  currentPage: NavPage;
  onSelectPage: (page: NavPage) => void;
  operationalLevel: string;
  activeAlertsCount: number;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
  isMobileOpen: boolean;
  onCloseMobile: () => void;
}

interface NavItem {
  id: NavPage;
  label: string;
  shortLabel: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: number | string;
  badgeColor?: string;
  description: string;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentPage,
  onSelectPage,
  operationalLevel,
  activeAlertsCount,
  isCollapsed,
  onToggleCollapse,
  isMobileOpen,
  onCloseMobile
}) => {
  const navItems: NavItem[] = [
    {
      id: 'overview',
      label: 'Overview',
      shortLabel: 'Overview',
      icon: LayoutDashboard,
      description: 'Command center & situational summary'
    },
    {
      id: 'map',
      label: 'Live GIS Map',
      shortLabel: 'GIS Map',
      icon: Map,
      description: 'Geospatial hazard telemetry & layers'
    },
    {
      id: 'flood',
      label: 'Flood Assessment',
      shortLabel: 'Flood',
      icon: Waves,
      description: 'Catchment ML surge & inundation predictor'
    },
    {
      id: 'landslide',
      label: 'Landslide Assessment',
      shortLabel: 'Landslide',
      icon: MountainSnow,
      description: 'Slope stability & precipitation trigger ML'
    },
    {
      id: 'evacuation',
      label: 'Evacuation Planner',
      shortLabel: 'Evacuation',
      icon: Compass,
      description: 'NetworkX dynamic route calculation'
    },
    {
      id: 'alerts',
      label: 'Alerts Centre',
      shortLabel: 'Alerts',
      icon: Bell,
      badge: activeAlertsCount > 0 ? activeAlertsCount : undefined,
      badgeColor: activeAlertsCount > 0 ? 'bg-rose-500 text-white' : undefined,
      description: 'Warning drafts & operational actions'
    },
    {
      id: 'exposure',
      label: 'Community Exposure',
      shortLabel: 'Exposure',
      icon: Users,
      description: 'Inundation envelopes & infrastructure'
    },
    {
      id: 'models',
      label: 'Data & Models',
      shortLabel: 'Models',
      icon: Database,
      description: 'Model metrics, SHAP, and pipeline specs'
    },
    {
      id: 'settings',
      label: 'Settings',
      shortLabel: 'Settings',
      icon: Settings,
      description: 'Corridor configs & simulation toggles'
    }
  ];

  // Op level styling
  const opLevelBadge = {
    CRITICAL: { bg: 'bg-rose-950/80 border-rose-700/80 text-rose-300', dot: 'bg-rose-500 animate-ping' },
    WARNING: { bg: 'bg-amber-950/80 border-amber-700/80 text-amber-300', dot: 'bg-amber-500 animate-pulse' },
    WATCH: { bg: 'bg-yellow-950/80 border-yellow-700/80 text-yellow-300', dot: 'bg-yellow-500' },
    NORMAL: { bg: 'bg-emerald-950/80 border-emerald-700/80 text-emerald-300', dot: 'bg-emerald-400' }
  }[operationalLevel] || { bg: 'bg-slate-900 border-slate-700 text-slate-300', dot: 'bg-slate-400' };

  return (
    <>
      {/* Mobile Backdrop */}
      {isMobileOpen && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 z-40 bg-black/70 backdrop-blur-sm lg:hidden transition-opacity"
        />
      )}

      {/* Persistent Sidebar */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 flex flex-col border-r border-[#1E293B] bg-[#0B1120] text-slate-200 transition-all duration-300 ease-in-out lg:static ${
          isCollapsed ? 'w-20' : 'w-64'
        } ${isMobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
      >
        {/* Sidebar Header: Brand & Identity */}
        <div className="flex h-16 items-center justify-between border-b border-[#1E293B] px-4">
          <div
            onClick={() => {
              onSelectPage('overview');
              onCloseMobile();
            }}
            className="flex cursor-pointer items-center gap-3 overflow-hidden"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-cyan-500/40 bg-cyan-950/60 text-cyan-400 shadow-[0_0_15px_rgba(6,182,212,0.25)]">
              <MountainSnow className="h-5 w-5" />
            </div>
            {!isCollapsed && (
              <div className="flex flex-col">
                <div className="flex items-center gap-1.5">
                  <span className="font-mono text-base font-black tracking-tight text-white">
                    HimaRakshak
                  </span>
                  <span className="rounded bg-cyan-950 px-1 py-0.2 font-mono text-[9px] font-bold text-cyan-400 border border-cyan-800">
                    EWS
                  </span>
                </div>
                <span className="text-[10px] text-slate-400 font-sans truncate">
                  Predict. Find Safety. Protect Lives.
                </span>
              </div>
            )}
          </div>

          {/* Close button on mobile */}
          <button
            onClick={onCloseMobile}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-[#141D2E] hover:text-white lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation Items List */}
        <div className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          <div className="mb-2 px-2 text-[10px] font-mono uppercase tracking-wider text-slate-400">
            {!isCollapsed ? 'Operations Navigation' : 'NAV'}
          </div>

          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentPage === item.id;

            return (
              <button
                key={item.id}
                onClick={() => {
                  onSelectPage(item.id);
                  onCloseMobile();
                }}
                title={isCollapsed ? item.label : undefined}
                className={`group relative flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-cyan-950/80 to-[#141D2E] text-cyan-300 font-bold shadow-sm border-l-4 border-cyan-400 pl-2.5'
                    : 'text-slate-300 hover:bg-[#141D2E] hover:text-white border-l-4 border-transparent'
                }`}
              >
                <Icon
                  className={`h-4 w-4 shrink-0 transition-colors ${
                    isActive ? 'text-cyan-400' : 'text-slate-400 group-hover:text-cyan-300'
                  }`}
                />

                {!isCollapsed && (
                  <div className="flex flex-1 items-center justify-between truncate">
                    <span className="truncate">{item.label}</span>
                    {item.badge !== undefined && (
                      <span
                        className={`ml-2 inline-flex items-center justify-center rounded-full px-1.5 py-0.5 text-[10px] font-bold ${
                          item.badgeColor || 'bg-slate-700 text-slate-200'
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </div>
                )}

                {/* Collapsed Tooltip Indicator */}
                {isCollapsed && item.badge !== undefined && (
                  <span className="absolute top-1.5 right-1.5 flex h-2 w-2 rounded-full bg-rose-500" />
                )}
              </button>
            );
          })}
        </div>

        {/* Threat Level Status Footer in Sidebar */}
        <div className="border-t border-[#1E293B] p-3">
          {!isCollapsed ? (
            <div className={`rounded-xl border p-2.5 ${opLevelBadge.bg}`}>
              <div className="flex items-center justify-between text-[11px] font-mono">
                <span className="text-slate-400">THREAT STATUS:</span>
                <span className="flex items-center gap-1.5 font-bold uppercase">
                  <span className={`h-2 w-2 rounded-full ${opLevelBadge.dot}`} />
                  {operationalLevel}
                </span>
              </div>
              <div className="mt-1 text-[10px] text-slate-400 font-mono truncate">
                Corridor: Chamoli (NH-07)
              </div>
            </div>
          ) : (
            <div className="flex justify-center" title={`Threat Status: ${operationalLevel}`}>
              <span className={`h-3 w-3 rounded-full ${opLevelBadge.dot}`} />
            </div>
          )}

          {/* Desktop Collapse Toggle */}
          <button
            onClick={onToggleCollapse}
            className="mt-2 hidden w-full items-center justify-center gap-2 rounded-lg p-1.5 text-xs text-slate-400 hover:bg-[#141D2E] hover:text-slate-200 lg:flex"
            title={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {isCollapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
            {!isCollapsed && <span className="font-mono text-[11px]">Minimize Sidebar</span>}
          </button>
        </div>
      </aside>
    </>
  );
};
