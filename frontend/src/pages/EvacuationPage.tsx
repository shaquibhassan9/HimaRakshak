import React from 'react';
import { Compass } from 'lucide-react';
import { RoutePanel } from '../components/RoutePanel';
import { HazardMap } from '../components/HazardMap';

interface EvacuationPageProps {
  locations: any[];
  shelters: any[];
  routeData: any;
  closedRoads: any[];
  mapData: any;
  districtRisks?: any;
  isCalculating: boolean;
  onCalculateRoute: (startNodeId: string, destShelterId?: string) => void;
  onSimulateRoadClosure: (edgeId?: string, originNodeId?: string, destShelterId?: string) => void;
  onResetClosures: (originNodeId?: string, destShelterId?: string) => void;
}

export const EvacuationPage: React.FC<EvacuationPageProps> = ({
  locations,
  shelters,
  routeData,
  closedRoads,
  mapData,
  districtRisks,
  isCalculating,
  onCalculateRoute,
  onSimulateRoadClosure,
  onResetClosures
}) => {
  const closedRoadIds = closedRoads.map((c) => c.edge_id);

  return (
    <div className="space-y-6 pb-12">
      {/* Page Header */}
      <div className="border-b border-slate-800 pb-4">
        <div className="flex items-center gap-2">
          <h2 className="text-xl font-black text-white font-mono tracking-tight">
            Statewide Dynamic Evacuation & Safe Haven Planner
          </h2>
          <span className="rounded bg-cyan-950 px-2 py-0.5 font-mono text-[10px] font-bold text-cyan-400 border border-cyan-800">
            13-District Live Dijkstra
          </span>
        </div>
        <p className="text-xs text-slate-400 mt-1">
          Multi-hazard safe evacuation routing across all 13 Uttarakhand districts and the Chamoli/Rudraprayag corridor. Edge costs dynamically factor in live Open-Meteo Flood & Landslide risk probabilities and road closures.
        </p>
      </div>

      {/* Grid: Route Controls (5 cols) + Route Visualizer Map (7 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Route Selector & Action Panel */}
        <div className="lg:col-span-5">
          <RoutePanel
            locations={locations}
            shelters={shelters}
            routeData={routeData}
            closedRoads={closedRoads}
            districtRisks={districtRisks}
            isCalculating={isCalculating}
            onCalculateRoute={onCalculateRoute}
            onSimulateRoadClosure={onSimulateRoadClosure}
            onResetClosures={onResetClosures}
          />
        </div>

        {/* Right Column: Live Evacuation Route Map */}
        <div className="lg:col-span-7 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-300 flex items-center gap-1.5">
              <Compass className="h-3.5 w-3.5 text-cyan-400" />
              <span>Active Navigable Route Geometry</span>
            </span>
            <span className="text-[11px] font-mono text-emerald-400">
              {routeData?.status === 'ROUTE_FOUND'
                ? `${routeData.origin_name} → ${routeData.destination_name} (${routeData.total_distance_km} km)`
                : routeData?.status === 'NO_SAFE_ROUTE'
                ? 'Corridor Severed'
                : 'Select origin & calculate'}
            </span>
          </div>

          <HazardMap
            mapData={mapData}
            districtRisks={districtRisks}
            activeRouteWaypoints={routeData?.waypoints}
            closedRoads={closedRoadIds}
            isFullHeight={true}
          />
        </div>
      </div>
    </div>
  );
};
