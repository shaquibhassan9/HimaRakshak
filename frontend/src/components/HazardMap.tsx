import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import { Layers, Compass, Maximize2, Shield, AlertTriangle, Eye } from 'lucide-react';

interface HazardMapProps {
  operationalLevel?: string;
  mapData?: {
    locations?: any;
    shelters?: any;
    roads?: any;
    hazard_polygons?: any;
  };
  districtRisks?: {
    data_mode?: string;
    districts?: any[];
  } | null;
  activeRouteWaypoints?: number[][];
  closedRoads?: string[];
  isFullHeight?: boolean;
  onSelectFeature?: (feature: any) => void;
}

export const HazardMap: React.FC<HazardMapProps> = ({
  operationalLevel = 'NORMAL',
  mapData,
  districtRisks,
  activeRouteWaypoints,
  closedRoads = [],
  isFullHeight = false,
  onSelectFeature
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const layersGroupRef = useRef<L.LayerGroup | null>(null);

  // Basemap & Layer controls (default to keyless Mountain Topo to avoid API-key tile watermarks)
  const [basemapType, setBasemapType] = useState<'dark' | 'topo'>('topo');
  const [showFloodPolygons, setShowFloodPolygons] = useState(true);
  const [showLandslidePolygons, setShowLandslidePolygons] = useState(true);
  const [showShelters, setShowShelters] = useState(true);
  const [showSettlements, setShowSettlements] = useState(true);
  const [showRoads, setShowRoads] = useState(true);
  const [layerMenuOpen, setLayerMenuOpen] = useState(false);

  // Initialize Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    if (!mapInstanceRef.current) {
      // Center on all of Uttarakhand [30.0668, 79.0193] at statewide zoom 8
      const map = L.map(mapContainerRef.current, {
        center: [30.0668, 79.0193],
        zoom: 8,
        zoomControl: false,
        attributionControl: false
      });

      L.control.zoom({ position: 'bottomright' }).addTo(map);

      mapInstanceRef.current = map;
      layersGroupRef.current = L.layerGroup().addTo(map);
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  // Update Basemap Tiles
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    map.eachLayer((layer) => {
      if (layer instanceof L.TileLayer) {
        map.removeLayer(layer);
      }
    });

    if (basemapType === 'dark') {
      L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 19,
        subdomains: 'abcd'
      }).addTo(map);
    } else {
      L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
        maxZoom: 17,
        subdomains: 'abc'
      }).addTo(map);
    }
  }, [basemapType]);

  // Render Vector Layers & GeoJSON Features
  useEffect(() => {
    const map = mapInstanceRef.current;
    const group = layersGroupRef.current;
    if (!map || !group) return;

    group.clearLayers();

    // 1. Hazard Polygons Overlay
    if (mapData?.hazard_polygons?.features) {
      mapData.hazard_polygons.features.forEach((feature: any) => {
        const hType = feature.properties?.hazard_type;
        const isFlood = hType === 'FLASH_FLOOD_INUNDATION';
        const isLandslide = hType === 'DEBRIS_FLOW_SLOPE_INSTABILITY';

        if (isFlood && !showFloodPolygons) return;
        if (isLandslide && !showLandslidePolygons) return;

        const coords = feature.geometry.coordinates[0].map((c: any) => [c[1], c[0]]);
        const poly = L.polygon(coords, {
          color: isFlood ? '#38bdf8' : '#ef4444',
          weight: 2,
          fillColor: isFlood ? '#0284c7' : '#dc2626',
          fillOpacity: operationalLevel === 'CRITICAL' ? 0.45 : 0.25,
          dashArray: isFlood ? '4, 4' : undefined
        });

        poly.bindPopup(`
          <div class="p-1 text-slate-100 font-sans">
            <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold ${
              isFlood ? 'bg-cyan-950 text-cyan-300 border border-cyan-700' : 'bg-rose-950 text-rose-300 border border-rose-700'
            } uppercase">
              ${isFlood ? 'SIMULATED FLOOD INUNDATION' : 'SIMULATED LANDSLIDE HAZARD ZONE'}
            </span>
            <h4 class="font-bold text-white text-sm mt-1">${feature.properties?.hazard_type}</h4>
            <p class="text-xs text-slate-300 mt-1">${feature.properties?.description}</p>
            <div class="mt-2 text-[10px] font-mono text-amber-400">
              [Demonstration GIS Envelope - SIH Prototype]
            </div>
          </div>
        `);
        group.addLayer(poly);
      });
    }

    // 2. Road Network Segments
    if (showRoads && mapData?.roads?.features) {
      mapData.roads.features.forEach((feature: any) => {
        const props = feature.properties || {};
        const roadId = props.id;
        const isClosed = closedRoads.includes(roadId) || props.is_closed;
        const coords = feature.geometry.coordinates.map((c: any) => [c[1], c[0]]);

        const line = L.polyline(coords, {
          color: isClosed ? '#ef4444' : '#64748b',
          weight: isClosed ? 4 : 3,
          opacity: 0.85,
          dashArray: isClosed ? '6, 6' : undefined
        });

        line.bindPopup(`
          <div class="p-1 text-slate-100 font-sans">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold ${
              isClosed ? 'bg-rose-950 text-rose-300 border border-rose-700' : 'bg-slate-800 text-slate-300'
            }">
              ${isClosed ? 'ROADWAY BLOCKED / HAZARDOUS' : 'NAVIGABLE ARTERIAL LINK'}
            </span>
            <h4 class="font-bold text-white text-sm mt-1">${props.name}</h4>
            <div class="mt-1 text-xs text-slate-300">
              Distance: ${props.distance_km} km | Base ETA: ${props.base_travel_time_mins} mins
            </div>
            ${
              isClosed
                ? `<div class="mt-2 text-xs font-semibold text-rose-300 bg-rose-950/60 p-1.5 rounded border border-rose-800">
                    Status: Impassable due to debris/flood water. Excluded from routing.
                  </div>`
                : ''
            }
          </div>
        `);

        group.addLayer(line);

        // Choke point icon on closed road
        if (isClosed && coords.length > 0) {
          const midPt = coords[Math.floor(coords.length / 2)];
          const blockIcon = L.divIcon({
            className: 'custom-block-icon',
            html: `
              <div class="flex h-6 w-6 items-center justify-center rounded-full bg-rose-600 text-white border-2 border-white shadow-[0_0_10px_rgba(239,68,68,0.9)] animate-pulse">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"></line></svg>
              </div>
            `,
            iconSize: [24, 24],
            iconAnchor: [12, 12]
          });
          const marker = L.marker(midPt, { icon: blockIcon });
          marker.bindPopup(`
            <div class="p-1">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-950 text-rose-300">ROAD CHOKE POINT</span>
              <p class="text-xs text-white mt-1">${props.name} - Road Closed</p>
            </div>
          `);
          group.addLayer(marker);
        }
      });
    }

    // 3. Active Evacuation Route Polyline
    if (activeRouteWaypoints && activeRouteWaypoints.length > 0) {
      const routeLine = L.polyline(activeRouteWaypoints as any, {
        color: '#10b981',
        weight: 6,
        opacity: 0.95
      });
      routeLine.bindPopup(`
        <div class="p-1">
          <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-950 text-emerald-300 border border-emerald-700">
            RECOMMENDED EVACUATION ROUTE
          </span>
          <p class="text-xs text-slate-300 mt-1">Calculated via Multi-Hazard Dijkstra Algorithm</p>
        </div>
      `);
      group.addLayer(routeLine);
    }

    // 4. Designated Shelters Markers
    if (showShelters && mapData?.shelters?.features) {
      mapData.shelters.features.forEach((feature: any) => {
        const props = feature.properties || {};
        const coords = [feature.geometry.coordinates[1], feature.geometry.coordinates[0]];

        const shelterIcon = L.divIcon({
          className: 'custom-shelter-icon',
          html: `
            <div class="flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-600 text-white border-2 border-emerald-200 shadow-[0_0_12px_rgba(16,185,129,0.7)] transition-transform hover:scale-110">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
            </div>
          `,
          iconSize: [32, 32],
          iconAnchor: [16, 16]
        });

        const marker = L.marker(coords as [number, number], { icon: shelterIcon });
        marker.bindPopup(`
          <div class="p-1 font-sans text-slate-100">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-950 text-emerald-300 border border-emerald-700">
              DESIGNATED SAFE HAVEN
            </span>
            <h4 class="font-bold text-white text-sm mt-1">${props.name}</h4>
            <div class="mt-2 space-y-1 text-[11px] font-mono border-t border-slate-800 pt-1.5">
              <div class="flex justify-between">
                <span class="text-slate-400">Elevation:</span>
                <span class="text-white font-bold">${props.elevation_m}m ASL</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Verified Capacity:</span>
                <span class="text-emerald-400 font-bold">${props.capacity} Persons</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Current Occupancy:</span>
                <span class="text-slate-200">${props.current_occupancy}</span>
              </div>
              <div class="mt-1 text-[10px] text-slate-400">
                Source: ${props.data_source}
              </div>
            </div>
          </div>
        `);
        group.addLayer(marker);
      });
    }

    // 5. Settlements / Villages Markers (skip dist_* when live districtRisks markers are loaded)
    const hasLiveDistricts = Boolean(districtRisks?.districts && districtRisks.districts.length > 0);
    if (showSettlements && mapData?.locations?.features) {
      mapData.locations.features.forEach((feature: any) => {
        const props = feature.properties || {};
        if (hasLiveDistricts && String(props.id || '').startsWith('dist_')) {
          return;
        }
        const coords = [feature.geometry.coordinates[1], feature.geometry.coordinates[0]];

        const vilIcon = L.divIcon({
          className: 'custom-village-icon',
          html: `
            <div class="h-4 w-4 rounded-full bg-cyan-500 border-2 border-slate-900 shadow-md ring-2 ring-cyan-700/60"></div>
          `,
          iconSize: [16, 16],
          iconAnchor: [8, 8]
        });

        const marker = L.marker(coords as [number, number], { icon: vilIcon });
        marker.bindPopup(`
          <div class="p-1 font-sans text-slate-100">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-cyan-950 text-cyan-300 border border-cyan-800">
              COMMUNITY SETTLEMENT
            </span>
            <h4 class="font-bold text-white text-sm mt-1">${props.name}</h4>
            <div class="mt-2 space-y-1 text-[11px] font-mono border-t border-slate-800 pt-1.5">
              <div class="flex justify-between">
                <span class="text-slate-400">Population:</span>
                <span class="text-white font-bold">${props.population?.toLocaleString()}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Vulnerable Individuals:</span>
                <span class="text-amber-400 font-bold">${props.vulnerable_pop?.toLocaleString()}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">River Distance:</span>
                <span class="text-slate-200">${props.distance_to_river_m}m</span>
              </div>
            </div>
          </div>
        `);

        marker.on('click', () => {
          onSelectFeature?.(feature);
        });

        group.addLayer(marker);
      });
    }

    // 6. Statewide 13-District Live Open-Meteo + ML Risk Markers
    if (hasLiveDistricts && districtRisks?.districts) {
      districtRisks.districts.forEach((d: any) => {
        const level = d.operational_level || 'NORMAL';
        const colorClass =
          level === 'CRITICAL'
            ? 'bg-rose-500 ring-rose-400/70'
            : level === 'WARNING'
            ? 'bg-amber-500 ring-amber-400/70'
            : level === 'WATCH'
            ? 'bg-yellow-400 ring-yellow-300/70'
            : 'bg-emerald-400 ring-emerald-300/60';

        const badgeClass =
          level === 'CRITICAL'
            ? 'bg-rose-950 text-rose-300 border-rose-700'
            : level === 'WARNING'
            ? 'bg-amber-950 text-amber-300 border-amber-700'
            : level === 'WATCH'
            ? 'bg-yellow-950 text-yellow-300 border-yellow-700'
            : 'bg-emerald-950 text-emerald-300 border-emerald-700';

        const districtIcon = L.divIcon({
          className: 'custom-district-icon',
          html: `
            <div class="flex flex-col items-center">
              <div class="h-4 w-4 rounded-full ${colorClass} border-2 border-slate-950 shadow-lg ring-4"></div>
              <span class="mt-0.5 rounded bg-slate-950/85 px-1.5 py-0.5 text-[9px] font-mono font-bold text-slate-100 border border-slate-700 whitespace-nowrap">${d.district}</span>
            </div>
          `,
          iconSize: [80, 32],
          iconAnchor: [40, 10]
        });

        const marker = L.marker([d.latitude, d.longitude], { icon: districtIcon });
        marker.bindPopup(`
          <div class="p-1 font-sans text-slate-100 min-w-[210px]">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${badgeClass}">
              ${level} • ${d.data_mode === 'live' ? 'LIVE OPEN-METEO' : 'FALLBACK'}
            </span>
            <h4 class="font-bold text-white text-sm mt-1">${d.district} District</h4>
            <div class="text-[10px] text-slate-400">${d.river_basin} • ${d.elevation_m}m ASL</div>
            <div class="mt-2 space-y-1 text-[11px] font-mono border-t border-slate-800 pt-1.5">
              <div class="flex justify-between">
                <span class="text-slate-400">Flood Risk:</span>
                <span class="text-sky-300 font-bold">${Math.round(d.flood_probability * 100)}% (${d.flood_risk_category})</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Landslide Risk:</span>
                <span class="text-rose-300 font-bold">${Math.round(d.landslide_probability * 100)}% (${d.landslide_risk_category})</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Rain (1h / 24h):</span>
                <span class="text-white">${d.rainfall_1h_mm} / ${d.rainfall_24h_mm} mm</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">River Level:</span>
                <span class="text-cyan-300">${d.river_level_m}m (${d.river_discharge_m3s} m³/s)</span>
              </div>
            </div>
          </div>
        `);

        marker.on('click', () => {
          onSelectFeature?.({
            properties: {
              name: `${d.district} District (${level})`,
              elevation_m: d.elevation_m,
              slope_degrees: d.slope_degrees,
              population: undefined,
              vulnerable_pop: undefined,
              distance_to_river_m: d.river_level_m
            }
          });
        });

        group.addLayer(marker);
      });
    }
  }, [
    mapData,
    districtRisks,
    operationalLevel,
    activeRouteWaypoints,
    closedRoads,
    showFloodPolygons,
    showLandslidePolygons,
    showShelters,
    showSettlements,
    showRoads
  ]);

  const handleRecenter = () => {
    mapInstanceRef.current?.setView([30.0668, 79.0193], 8, { animate: true });
  };

  return (
    <div
      className={`relative w-full overflow-hidden rounded-xl border border-slate-800 bg-slate-950 ${
        isFullHeight ? 'h-full min-h-[620px]' : 'h-[460px] lg:h-[500px]'
      }`}
    >
      <div ref={mapContainerRef} className="h-full w-full" />

      {/* Floating Toolbar */}
      <div className="absolute left-3 top-3 z-[400] flex flex-wrap items-center gap-2">
        {/* Basemap Switcher */}
        <div className="flex rounded-lg border border-slate-700 bg-slate-900/90 p-1 shadow-lg backdrop-blur-sm">
          <button
            onClick={() => setBasemapType('dark')}
            className={`rounded px-2.5 py-1 text-[11px] font-semibold transition-all ${
              basemapType === 'dark' ? 'bg-cyan-600 text-white font-bold' : 'text-slate-400 hover:text-white'
            }`}
          >
            Tactical Dark
          </button>
          <button
            onClick={() => setBasemapType('topo')}
            className={`rounded px-2.5 py-1 text-[11px] font-semibold transition-all ${
              basemapType === 'topo' ? 'bg-cyan-600 text-white font-bold' : 'text-slate-400 hover:text-white'
            }`}
          >
            Mountain Topo
          </button>
        </div>

        {/* GIS Layers Toggle Menu */}
        <div className="relative">
          <button
            onClick={() => setLayerMenuOpen(!layerMenuOpen)}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900/90 px-3 py-1.5 text-xs font-semibold text-slate-200 shadow-lg backdrop-blur-sm hover:bg-slate-800"
          >
            <Layers className="h-3.5 w-3.5 text-cyan-400" />
            <span>Map Layers</span>
          </button>

          {layerMenuOpen && (
            <div className="absolute left-0 top-full mt-2 w-56 rounded-xl border border-slate-700 bg-slate-900/95 p-3 shadow-2xl backdrop-blur-md z-50 text-xs">
              <div className="flex items-center justify-between border-b border-slate-800 pb-2 font-mono font-bold text-slate-300">
                <span>Active GIS Layers</span>
              </div>
              <div className="mt-2.5 space-y-2">
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-cyan-300">Flood Inundation Polygons</span>
                  <input
                    type="checkbox"
                    checked={showFloodPolygons}
                    onChange={(e) => setShowFloodPolygons(e.target.checked)}
                    className="rounded bg-slate-800 text-cyan-500"
                  />
                </label>
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-rose-300">Landslide Hazard Zones</span>
                  <input
                    type="checkbox"
                    checked={showLandslidePolygons}
                    onChange={(e) => setShowLandslidePolygons(e.target.checked)}
                    className="rounded bg-slate-800 text-rose-500"
                  />
                </label>
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-emerald-400">Designated Safe Havens</span>
                  <input
                    type="checkbox"
                    checked={showShelters}
                    onChange={(e) => setShowShelters(e.target.checked)}
                    className="rounded bg-slate-800 text-emerald-500"
                  />
                </label>
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-cyan-400">Settlements / Villages</span>
                  <input
                    type="checkbox"
                    checked={showSettlements}
                    onChange={(e) => setShowSettlements(e.target.checked)}
                    className="rounded bg-slate-800 text-cyan-500"
                  />
                </label>
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-slate-300">Road Network (NH-07/107)</span>
                  <input
                    type="checkbox"
                    checked={showRoads}
                    onChange={(e) => setShowRoads(e.target.checked)}
                    className="rounded bg-slate-800 text-slate-400"
                  />
                </label>
              </div>
            </div>
          )}
        </div>

        {/* Recenter */}
        <button
          onClick={handleRecenter}
          title="Recenter to Chamoli Corridor"
          className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900/90 p-1.5 text-xs font-semibold text-slate-300 shadow-lg backdrop-blur-sm hover:bg-slate-800"
        >
          <Compass className="h-4 w-4 text-cyan-400" />
        </button>
      </div>

      {/* Floating Tactical Legend */}
      <div className="absolute bottom-3 left-3 z-[400] max-w-xs rounded-xl border border-slate-800 bg-slate-950/90 p-2.5 text-[11px] shadow-2xl backdrop-blur-md hidden sm:block">
        <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-slate-400">
          GIS Map Legend
        </div>
        <div className="mt-1.5 grid grid-cols-2 gap-x-3 gap-y-1">
          <div className="flex items-center gap-1.5">
            <span className="h-2 w-3 rounded-sm bg-cyan-500" />
            <span className="text-slate-300">Flood Inundation</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-2 w-3 rounded-sm bg-rose-500" />
            <span className="text-slate-300">Landslide Hazard</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            <span className="text-slate-300">Safe Haven</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-cyan-400" />
            <span className="text-slate-300">Settlement</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-1.5 w-3 rounded-full bg-emerald-500" />
            <span className="text-slate-300">Candidate Route</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-1.5 w-3 rounded-full bg-rose-500" />
            <span className="text-rose-400">Blocked Road</span>
          </div>
        </div>
      </div>
    </div>
  );
};
