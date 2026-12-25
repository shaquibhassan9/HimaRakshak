import React, { useState } from 'react';
import { Layers, MapPin, Shield, Users, AlertTriangle, Compass, CheckCircle } from 'lucide-react';
import { HazardMap } from '../components/HazardMap';
import { RiskBadge } from '../components/RiskBadge';
import { NavPage } from '../components/Sidebar';

interface HazardMapPageProps {
  operationalLevel: string;
  mapData: any;
  districtRisks?: any;
  exposure: any;
  onNavigate: (page: NavPage) => void;
}

export const HazardMapPage: React.FC<HazardMapPageProps> = ({
  operationalLevel,
  mapData,
  districtRisks,
  exposure,
  onNavigate
}) => {
  const [selectedFeature, setSelectedFeature] = useState<any>(null);

  const locations = mapData?.locations?.features || [];
  const shelters = mapData?.shelters?.features || [];

  return (
    <div className="space-y-6 pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-black text-white font-mono tracking-tight">
              Interactive GIS Hazard Map
            </h2>
            <RiskBadge level={operationalLevel} size="sm" />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Real-time geospatial visualization of flash flood inundation buffers, steep slope instability corridors, and safe havens.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onNavigate('evacuation')}
            className="inline-flex items-center gap-1.5 rounded-lg bg-cyan-600 px-3.5 py-2 text-xs font-bold text-white hover:bg-cyan-500 shadow"
          >
            <Compass className="h-4 w-4" />
            <span>Open Evacuation Planner</span>
          </button>
        </div>
      </div>

      {/* Main Map Workspace with Side Feature Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Full-Height Map Container (8 cols) */}
        <div className="lg:col-span-8">
          <HazardMap
            operationalLevel={operationalLevel}
            mapData={mapData}
            districtRisks={districtRisks}
            isFullHeight={true}
            onSelectFeature={(feat) => setSelectedFeature(feat)}
          />
        </div>

        {/* Feature Inspector & Exposure Breakdown (4 cols) */}
        <div className="lg:col-span-4 space-y-4">
          {/* Selected Feature Card */}
          <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-lg">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-2">
              <span className="text-xs font-bold text-slate-300">Feature Inspector</span>
              <span className="text-[10px] font-mono text-cyan-400">GIS Telemetry</span>
            </div>

            {selectedFeature ? (
              <div className="mt-3 space-y-2 text-xs">
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-cyan-400" />
                  <h4 className="font-bold text-white text-sm">
                    {selectedFeature.properties?.name}
                  </h4>
                </div>
                <div className="rounded bg-slate-950 p-2.5 font-mono text-[11px] text-slate-300 space-y-1">
                  <div>
                    Elevation:{' '}
                    <strong className="text-white">
                      {selectedFeature.properties?.elevation_m}m ASL
                    </strong>
                  </div>
                  <div>
                    Population:{' '}
                    <strong className="text-white">
                      {selectedFeature.properties?.population?.toLocaleString()}
                    </strong>
                  </div>
                  <div>
                    Vulnerable Group:{' '}
                    <strong className="text-amber-400">
                      {selectedFeature.properties?.vulnerable_pop?.toLocaleString()}
                    </strong>
                  </div>
                  <div>
                    River Proximity:{' '}
                    <strong className="text-sky-300">
                      {selectedFeature.properties?.distance_to_river_m}m
                    </strong>
                  </div>
                  <div>
                    Slope Gradient:{' '}
                    <strong className="text-rose-300">
                      {selectedFeature.properties?.slope_degrees}°
                    </strong>
                  </div>
                </div>
              </div>
            ) : (
              <div className="py-8 text-center text-xs text-slate-500">
                Click any settlement or shelter marker on the map to inspect its real-time
                topographic and vulnerability attributes.
              </div>
            )}
          </div>

          {/* Population Exposure Matrix */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-lg backdrop-blur-sm">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2">
              <div className="flex items-center gap-1.5">
                <Users className="h-4 w-4 text-emerald-400" />
                <span className="text-xs font-bold text-slate-300">Exposure Telemetry</span>
              </div>
              <span className="rounded bg-amber-950/60 px-1.5 py-0.5 text-[9px] font-mono font-bold text-amber-400 border border-amber-800/60">
                DEMO
              </span>
            </div>

            <div className="mt-3 space-y-2 text-xs">
              <div className="flex justify-between py-1 border-b border-slate-800/60 font-mono">
                <span className="text-slate-400">Monitored Settlements:</span>
                <span className="text-white font-bold">{locations.length}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800/60 font-mono">
                <span className="text-slate-400">Exposed Population:</span>
                <span className="text-amber-400 font-bold">
                  {exposure?.total_population_exposed?.toLocaleString() || '18,450'}
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800/60 font-mono">
                <span className="text-slate-400">Vulnerable Individuals:</span>
                <span className="text-rose-400 font-bold">
                  {exposure?.vulnerable_individuals_count?.toLocaleString() || '3,210'}
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800/60 font-mono">
                <span className="text-slate-400">Safe Havens Operational:</span>
                <span className="text-emerald-400 font-bold">{shelters.length} Available</span>
              </div>
            </div>

            <div className="mt-4 rounded-lg bg-slate-950 p-2.5 text-[11px] text-slate-400 leading-relaxed border border-slate-800">
              {exposure?.disclaimer ||
                'Population exposure figures denote inhabitants residing within the hydrological study envelope.'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
