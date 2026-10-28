import React, { useState } from 'react';
import {
  Users,
  Shield,
  Building2,
  AlertTriangle,
  MapPin,
  Compass,
  ArrowRight,
  Info,
  CheckCircle,
  Search,
  Filter,
  Layers,
  FileText
} from 'lucide-react';
import { RiskBadge } from '../components/RiskBadge';
import { NavPage } from '../components/Sidebar';

interface CommunityExposurePageProps {
  exposure: any;
  operationalLevel: string;
  mapData?: any;
  onNavigate: (page: NavPage) => void;
}

export const CommunityExposurePage: React.FC<CommunityExposurePageProps> = ({
  exposure,
  operationalLevel,
  mapData,
  onNavigate
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [threatFilter, setThreatFilter] = useState('ALL');

  const details = exposure?.details || [];

  const filteredDetails = details.filter((item: any) => {
    const matchesSearch = item.name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesThreat = threatFilter === 'ALL' || item.local_threat === threatFilter;
    return matchesSearch && matchesThreat;
  });

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E293B] pb-4">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950 border border-cyan-800 text-cyan-400">
              <Users className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-black font-mono tracking-tight text-white">
              Community Exposure & Vulnerability Telemetry
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Geographic intersection analysis of settlements, vulnerable populations, and critical lifeline infrastructure across the Chamoli monitoring corridor.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onNavigate('evacuation')}
            className="inline-flex items-center gap-1.5 rounded-xl bg-cyan-500 px-3.5 py-2 text-xs font-bold text-slate-950 hover:bg-cyan-400 shadow transition-colors"
          >
            <Compass className="h-4 w-4" />
            <span>Evacuation Planner</span>
          </button>
        </div>
      </div>

      {/* Mandatory Data Integrity & Provenance Alert */}
      <div className="rounded-xl border border-cyan-900/60 bg-[#141D2E] p-4 text-xs text-slate-300 space-y-2">
        <div className="flex items-center gap-2 font-bold text-cyan-400">
          <Info className="h-4 w-4" />
          <span>Data Provenance & Exposure Scope Disclaimer</span>
        </div>
        <p className="text-[11px] text-slate-300 leading-relaxed">
          {exposure?.disclaimer ||
            'Population exposure metrics represent documented inhabitants residing within the physical hazard envelope based on District Census records. They do not represent expected casualties or mandatory evacuation orders. All emergency actions must be coordinated through authorized District Emergency Operations Centers (DEOC).'}
        </p>
        <div className="flex flex-wrap items-center gap-4 text-[10px] font-mono text-slate-400 pt-1 border-t border-slate-800/80">
          <span>Source: Census of India & Chamoli DDMP</span>
          <span>•</span>
          <span>Coverage: Alaknanda / Mandakini Valleys</span>
          <span>•</span>
          <span className="text-emerald-400">Verified Shelters: {exposure?.shelters_available_count || 6} Registered</span>
        </div>
      </div>

      {/* 4 Summary Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-md">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-mono uppercase">Monitored Inhabitants</span>
            <Users className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="mt-2 text-3xl font-black font-mono text-white">
            {exposure?.total_population_exposed?.toLocaleString() || '18,500'}
          </div>
          <span className="text-[10px] text-slate-400 mt-1 block">
            Across {exposure?.exposed_villages_count || 6} corridor settlements
          </span>
        </div>

        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-md">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-mono uppercase">High-Vulnerability Pop</span>
            <AlertTriangle className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-2 text-3xl font-black font-mono text-amber-400">
            {exposure?.vulnerable_individuals_count?.toLocaleString() || '3,420'}
          </div>
          <span className="text-[10px] text-slate-400 mt-1 block">
            Elderly, infants, and mobility-impaired
          </span>
        </div>

        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-md">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-mono uppercase">Critical Lifelines</span>
            <Building2 className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-3xl font-black font-mono text-white">
            {exposure?.critical_infrastructure_count || 14}
          </div>
          <span className="text-[10px] text-slate-400 mt-1 block">
            Bridges, power substations, hospitals
          </span>
        </div>

        <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-md">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-mono uppercase">Road Links Monitored</span>
            <Layers className="h-4 w-4 text-purple-400" />
          </div>
          <div className="mt-2 text-3xl font-black font-mono text-purple-400">
            {exposure?.roads_at_risk_count || 3} Segments
          </div>
          <span className="text-[10px] text-slate-400 mt-1 block">
            NH-07 arterial & MDR-27 mountain pass
          </span>
        </div>
      </div>

      {/* Settlement Exposure Table */}
      <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b border-[#1E293B] pb-3">
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <MapPin className="h-4 w-4 text-cyan-400" />
              Settlement Inundation & Slope Exposure Matrix
            </h3>
            <span className="text-[11px] text-slate-400">
              Spatial attributes linked to hydro-meteorological threshold triggers
            </span>
          </div>

          {/* Filters */}
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <div className="relative">
              <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
              <input
                type="text"
                placeholder="Search village..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="rounded-lg border border-slate-800 bg-[#0B1120] pl-8 pr-3 py-1 text-xs text-white placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <select
              value={threatFilter}
              onChange={(e) => setThreatFilter(e.target.value)}
              className="rounded-lg border border-slate-800 bg-[#0B1120] px-2.5 py-1 text-xs text-white focus:border-cyan-500 focus:outline-none"
            >
              <option value="ALL">All Threat Levels</option>
              <option value="CRITICAL">Critical Only</option>
              <option value="HIGH">High Only</option>
              <option value="MODERATE">Moderate Only</option>
              <option value="LOW">Low Only</option>
            </select>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400">
                <th className="py-2.5 px-3">Settlement / Hub</th>
                <th className="py-2.5 px-3">Population</th>
                <th className="py-2.5 px-3">Vulnerable</th>
                <th className="py-2.5 px-3">Elevation</th>
                <th className="py-2.5 px-3">River Proximity</th>
                <th className="py-2.5 px-3">Slope Gradient</th>
                <th className="py-2.5 px-3">Local Threat</th>
                <th className="py-2.5 px-3">Primary Shelter</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-sans">
              {filteredDetails.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-6 text-center text-slate-400">
                    No settlements match the search filter.
                  </td>
                </tr>
              ) : (
                filteredDetails.map((item: any) => (
                  <tr key={item.settlement_id} className="hover:bg-[#0B1120]/60 transition-colors">
                    <td className="py-3 px-3 font-semibold text-white">
                      <div className="flex items-center gap-2">
                        <span className="h-1.5 w-1.5 rounded-full bg-cyan-400" />
                        {item.name}
                      </div>
                    </td>
                    <td className="py-3 px-3 font-mono text-slate-300">
                      {item.population?.toLocaleString()}
                    </td>
                    <td className="py-3 px-3 font-mono text-amber-400">
                      {item.vulnerable_pop?.toLocaleString()}
                    </td>
                    <td className="py-3 px-3 font-mono text-slate-400">{item.elevation_m}m</td>
                    <td className="py-3 px-3 font-mono text-slate-400">
                      <span className={item.distance_to_river_m < 80 ? 'text-rose-400 font-bold' : ''}>
                        {item.distance_to_river_m}m
                      </span>
                    </td>
                    <td className="py-3 px-3 font-mono text-slate-400">
                      <span className={item.slope_degrees > 30 ? 'text-amber-400 font-bold' : ''}>
                        {item.slope_degrees}°
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <RiskBadge level={item.local_threat} size="sm" />
                    </td>
                    <td className="py-3 px-3">
                      <span className="rounded bg-emerald-950/70 border border-emerald-800 px-2 py-0.5 text-[10px] font-mono text-emerald-300">
                        {item.recommended_shelter_id?.replace('shelter_', '').replace('_', ' ') || 'Verified Safe Haven'}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
