import React, { useMemo, useState } from 'react';
import {
  Compass,
  AlertTriangle,
  RotateCcw,
  Ban,
  Radio,
  ArrowRight,
  Activity
} from 'lucide-react';
import { RiskBadge } from './RiskBadge';

interface RoutePanelProps {
  locations: any[];
  shelters: any[];
  routeData: any | null;
  closedRoads: any[];
  districtRisks?: {
    districts?: any[];
  } | null;
  isCalculating: boolean;
  onCalculateRoute: (startNodeId: string, destShelterId?: string) => void;
  onSimulateRoadClosure: (edgeId?: string, originNodeId?: string, destShelterId?: string) => void;
  onResetClosures: (originNodeId?: string, destShelterId?: string) => void;
}

export const RoutePanel: React.FC<RoutePanelProps> = ({
  locations,
  shelters,
  routeData,
  closedRoads,
  districtRisks,
  isCalculating,
  onCalculateRoute,
  onSimulateRoadClosure,
  onResetClosures
}) => {
  const [startNode, setStartNode] = useState<string>('dist_chamoli');
  const [destShelter, setDestShelter] = useState<string>('shelter_chamoli_polytechnic');

  const districtLocations = useMemo(
    () => locations.filter((loc) => String(loc.properties?.id || '').startsWith('dist_')),
    [locations]
  );
  const villageLocations = useMemo(
    () => locations.filter((loc) => !String(loc.properties?.id || '').startsWith('dist_')),
    [locations]
  );

  const selectedLocProps = useMemo(() => {
    const match = locations.find((loc) => loc.properties?.id === startNode);
    return match?.properties || {};
  }, [locations, startNode]);

  // Match live Open-Meteo risk for the selected district (or Chamoli for vil_* corridor)
  const selectedLiveRisk = useMemo(() => {
    const list = districtRisks?.districts || [];
    if (!list.length) return null;
    const distName = selectedLocProps.district || 'Chamoli';
    return (
      list.find(
        (d: any) =>
          d.district === distName ||
          `dist_${String(d.district || '').toLowerCase().replace(/\s+/g, '_')}` === startNode
      ) || list[0]
    );
  }, [districtRisks, selectedLocProps, startNode]);

  const handleOriginChange = (newOriginId: string) => {
    setStartNode(newOriginId);
    const match = locations.find((loc) => loc.properties?.id === newOriginId);
    const primaryShelter = match?.properties?.primary_shelter_id;
    if (primaryShelter) {
      setDestShelter(primaryShelter);
      onCalculateRoute(newOriginId, primaryShelter);
    } else {
      onCalculateRoute(newOriginId, destShelter);
    }
  };

  const handleCompute = () => {
    onCalculateRoute(startNode, destShelter || undefined);
  };

  const handleSimulateBlock = () => {
    const activeEdgeId = routeData?.segments?.[0]?.edge_id || 'edge_chamoli_nandaprayag';
    onSimulateRoadClosure(activeEdgeId, startNode, destShelter || undefined);
  };

  const handleReset = () => {
    onResetClosures(startNode, destShelter || undefined);
  };

  const isNoSafeRoute = routeData?.status === 'NO_SAFE_ROUTE';

  return (
    <div className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-xl">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-cyan-950/70 p-2 text-cyan-400 border border-cyan-800/60">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <h3 className="font-bold text-white text-base">Evacuation Route Optimizer</h3>
            <p className="text-[11px] text-slate-400">
              13-District Multi-Hazard Dijkstra Engine with live Open-Meteo risk weighting
            </p>
          </div>
        </div>
      </div>

      {/* Origin and Destination Selectors */}
      <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-1">
            Origin District / Corridor Settlement
          </label>
          <select
            value={startNode}
            onChange={(e) => handleOriginChange(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-medium text-slate-200 focus:border-cyan-500 focus:outline-none"
          >
            {districtLocations.length > 0 && (
              <optgroup label="All 13 Uttarakhand Districts">
                {districtLocations.map((loc) => {
                  const props = loc.properties || {};
                  return (
                    <option key={props.id} value={props.id}>
                      {props.district || props.name} ({props.elevation_m}m)
                    </option>
                  );
                })}
              </optgroup>
            )}
            {villageLocations.length > 0 && (
              <optgroup label="Chamoli / Rudraprayag Corridor Villages">
                {villageLocations.map((loc) => {
                  const props = loc.properties || {};
                  return (
                    <option key={props.id} value={props.id}>
                      {props.name} (Pop: {props.population?.toLocaleString()})
                    </option>
                  );
                })}
              </optgroup>
            )}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-1">
            Designated High-Ground Safe Haven
          </label>
          <select
            value={destShelter}
            onChange={(e) => setDestShelter(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-medium text-slate-200 focus:border-cyan-500 focus:outline-none"
          >
            {shelters.map((sh) => {
              const props = sh.properties || {};
              return (
                <option key={props.id} value={props.id}>
                  {props.name} (Cap: {props.capacity})
                </option>
              );
            })}
          </select>
        </div>
      </div>

      {/* Live Risk Snapshot for Selected Origin */}
      {selectedLiveRisk && (
        <div className="mt-3 rounded-xl border border-slate-800 bg-slate-950/75 p-3">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-bold text-slate-300 flex items-center gap-1.5">
              <Activity className="h-3.5 w-3.5 text-cyan-400" />
              <span>{selectedLiveRisk.district} Live Risk Context</span>
            </span>
            <RiskBadge level={selectedLiveRisk.operational_level || 'NORMAL'} size="sm" />
          </div>
          <div className="grid grid-cols-4 gap-2 text-[11px] font-mono">
            <div>
              <span className="text-slate-500 block text-[9px]">FLOOD</span>
              <span className="text-sky-300 font-bold">
                {Math.round(selectedLiveRisk.flood_probability * 100)}%
              </span>
            </div>
            <div>
              <span className="text-slate-500 block text-[9px]">LANDSLIDE</span>
              <span className="text-rose-300 font-bold">
                {Math.round(selectedLiveRisk.landslide_probability * 100)}%
              </span>
            </div>
            <div>
              <span className="text-slate-500 block text-[9px]">RAIN 24H</span>
              <span className="text-white font-bold">{selectedLiveRisk.rainfall_24h_mm} mm</span>
            </div>
            <div>
              <span className="text-slate-500 block text-[9px]">RIVER</span>
              <span className="text-cyan-300 font-bold">{selectedLiveRisk.river_level_m} m</span>
            </div>
          </div>
        </div>
      )}

      {/* Action Buttons: Compute & Simulation Controls */}
      <div className="mt-4 flex flex-wrap items-center gap-2">
        <button
          onClick={handleCompute}
          disabled={isCalculating}
          className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg bg-cyan-600 px-4 py-2.5 text-xs font-bold text-white shadow-lg hover:bg-cyan-500 transition-colors disabled:opacity-50"
        >
          <Compass className="h-4 w-4" />
          <span>{isCalculating ? 'Computing Optimal Route...' : 'Calculate Safe Route'}</span>
        </button>

        <button
          onClick={handleSimulateBlock}
          className="inline-flex items-center gap-1.5 rounded-lg border border-rose-800/80 bg-rose-950/80 px-3 py-2.5 text-xs font-bold text-rose-200 hover:bg-rose-900 transition-colors"
        >
          <Ban className="h-4 w-4 text-rose-400" />
          <span>Simulate Road Block</span>
        </button>

        {closedRoads.length > 0 && (
          <button
            onClick={handleReset}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-3 py-2.5 text-xs font-semibold text-slate-300 hover:bg-slate-700"
          >
            <RotateCcw className="h-4 w-4" />
            <span>Reopen Roads</span>
          </button>
        )}
      </div>

      {/* Active Road Closures Banner */}
      {closedRoads.length > 0 && (
        <div className="mt-4 rounded-lg border border-rose-800/70 bg-rose-950/40 p-3 text-xs text-rose-200">
          <div className="flex items-center gap-2 font-bold text-rose-300">
            <AlertTriangle className="h-4 w-4 text-rose-400" />
            <span>Active Roadway Choke Point(s) Detected ({closedRoads.length}):</span>
          </div>
          <ul className="mt-1 list-disc pl-5 space-y-0.5 text-[11px] text-rose-200">
            {closedRoads.map((cr, idx) => (
              <li key={idx}>
                <strong>{cr.name}:</strong> {cr.reason}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* CRITICAL "NO SAFE ROUTE" EMERGENCY PROTOCOL */}
      {isNoSafeRoute && (
        <div className="mt-5 rounded-xl border-2 border-rose-600 bg-rose-950/80 p-5 shadow-[0_0_25px_rgba(244,63,94,0.4)] animate-pulse">
          <div className="flex items-center gap-2 text-rose-300">
            <Ban className="h-6 w-6 text-rose-400" />
            <h4 className="font-mono text-base font-black tracking-wider uppercase">
              NO SAFE ROUTE AVAILABLE — ACCESS SEVERED
            </h4>
          </div>

          <p className="mt-2 text-xs font-semibold text-rose-100 leading-relaxed">
            All outward arterial corridors to designated havens are compromised by active slope
            collapse or deep flood waters.
          </p>

          <div className="mt-3 rounded-lg bg-black/60 p-3 font-mono text-xs text-rose-200 space-y-1.5 border border-rose-800">
            <div className="font-bold text-amber-300">
              MANDATED VERTICAL EVACUATION DIRECTIVES:
            </div>
            <div>
              1. <strong>Do NOT enter road corridors</strong> or attempt to cross moving water.
            </div>
            <div>
              2. <strong>Move vertically</strong>: Ascend to reinforced multi-story concrete structures
              or stable bedrock ridges at least 30m above river level.
            </div>
            <div className="flex items-center gap-1.5 text-cyan-300 font-bold">
              <Radio className="h-3.5 w-3.5" />
              <span>SDRF Tactical Net: 158.425 MHz (VHF Channel 4)</span>
            </div>
            <div>3. Await official aerial rescue staging instructions.</div>
          </div>
        </div>
      )}

      {/* Route Calculation Results */}
      {routeData && !isNoSafeRoute && (
        <div className="mt-5 space-y-4">
          {/* Summary Metric Strip */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 rounded-xl border border-slate-800 bg-slate-950/70 p-3">
            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Total Distance</span>
              <div className="font-mono text-lg font-bold text-white">
                {routeData.total_distance_km} <span className="text-xs text-slate-400">km</span>
              </div>
            </div>

            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Estimated ETA</span>
              <div className="font-mono text-lg font-bold text-cyan-400">
                {routeData.estimated_travel_time_mins}{' '}
                <span className="text-xs text-slate-400">min</span>
              </div>
            </div>

            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Haven Capacity</span>
              <div className="font-mono text-lg font-bold text-emerald-400">
                {routeData.shelter_capacity}{' '}
                <span className="text-xs text-slate-400">spots</span>
              </div>
            </div>

            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Safety Rating</span>
              <div className="font-mono text-xs font-bold text-emerald-300 mt-1 truncate">
                {routeData.overall_safety_rating}
              </div>
            </div>
          </div>

          {/* Alternative Route Detour Notice */}
          {routeData.closed_roads_encountered?.length > 0 && (
            <div className="rounded-lg border border-amber-600/70 bg-amber-950/40 p-3 text-xs text-amber-200">
              <strong className="text-amber-300">DYNAMIC DETOUR IN EFFECT: </strong>
              The blocked primary corridor was avoided. Traffic has been rerouted via the safest
              available bypass corridor to <strong>{routeData.destination_name}</strong>.
            </div>
          )}

          {/* Path Node Sequence */}
          <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-xs">
            <span className="font-semibold text-slate-300">Waypoints Transit Order:</span>
            <div className="mt-2 flex flex-wrap items-center gap-1.5 font-mono text-[11px] text-slate-400">
              {routeData.path_nodes.map((node: string, i: number) => (
                <React.Fragment key={i}>
                  <span
                    className={`rounded px-2 py-0.5 font-bold ${
                      i === 0
                        ? 'bg-cyan-950 text-cyan-300 border border-cyan-800'
                        : i === routeData.path_nodes.length - 1
                        ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                        : 'bg-slate-800 text-slate-300'
                    }`}
                  >
                    {node
                      .replace('vil_', '')
                      .replace('dist_', '')
                      .replace('haven_', 'SHELTER:')
                      .toUpperCase()}
                  </span>
                  {i < routeData.path_nodes.length - 1 && (
                    <ArrowRight className="h-3 w-3 text-slate-600" />
                  )}
                </React.Fragment>
              ))}
            </div>
          </div>

          {/* Hazard Warnings & Guidance */}
          <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-3 text-xs text-slate-300 space-y-1.5">
            {routeData.hazard_warnings?.length > 0 && (
              <div className="space-y-1 pb-1.5 border-b border-slate-800/80 text-[11px] text-amber-300">
                {routeData.hazard_warnings.map((w: string, i: number) => (
                  <div key={i}>• {w}</div>
                ))}
              </div>
            )}
            <div className="font-semibold text-white">Emergency Guidance:</div>
            <p className="text-slate-300 leading-relaxed">{routeData.emergency_guidance}</p>
            <div className="text-[10px] text-slate-500 pt-1 border-t border-slate-900">
              {routeData.disclaimer}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
