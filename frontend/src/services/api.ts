/**
 * HimaRakshak API Client Service.
 * Centralized HTTP service to interface with FastAPI backend.
 */

function resolveApiBaseUrl(): string {
  const raw = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api')
    .trim()
    .replace(/\/+$/, '');
  return raw.endsWith('/api') ? raw : `${raw}/api`;
}

export const API_BASE_URL = resolveApiBaseUrl();

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {})
  };

  try {
    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`API error ${response.status}: ${errorText || response.statusText}`);
    }
    return (await response.json()) as T;
  } catch (err: any) {
    console.error(`Failed request to ${url}:`, err);
    throw err;
  }
}

export const api = {
  // Health & Models Metadata
  getHealth: () => request<any>('/health'),
  getModelsInfo: () => request<any>('/predict/models-info'),

  // Weather
  getWeather: (lat?: number, lon?: number) => {
    const query = lat && lon ? `?lat=${lat}&lon=${lon}` : '';
    return request<any>(`/weather/current${query}`);
  },

  // Machine Learning Hazard Predictions
  predictFlood: (payload: {
    rainfall_1h_mm: number;
    rainfall_3h_mm: number;
    rainfall_6h_mm: number;
    rainfall_24h_mm: number;
    forecast_precip_next3h_mm?: number;
    soil_moisture_fraction?: number;
    river_level_m: number;
    river_level_change_1h_m: number;
    elevation_m?: number;
    slope_degrees?: number;
    distance_to_river_m?: number;
  }) => request<any>('/predict/flood', { method: 'POST', body: JSON.stringify(payload) }),

  predictLandslide: (payload: {
    rainfall_1h_mm: number;
    rainfall_3h_mm: number;
    rainfall_6h_mm: number;
    rainfall_24h_mm: number;
    antecedent_rainfall_7d_mm: number;
    soil_moisture_fraction?: number;
    slope_angle_degrees: number;
    elevation_m?: number;
    terrain_curvature?: number;
    historical_landslide_density?: number;
  }) => request<any>('/predict/landslide', { method: 'POST', body: JSON.stringify(payload) }),

  // Multi-Hazard Risk & GIS
  assessHazards: () => request<any>('/hazards/assess', { method: 'POST' }),
  getDistrictsLive: () => request<any>('/hazards/districts-live'),
  getHazardMap: (operationalLevel: string = 'NORMAL') =>
    request<any>(`/hazards/map?operational_level=${operationalLevel}`),
  getExposure: (operationalLevel: string = 'NORMAL') =>
    request<any>(`/exposure?operational_level=${operationalLevel}`),

  // Evacuation & Dynamic Routing
  calculateRoute: (startNodeId: string, destinationShelterId?: string) =>
    request<any>('/evacuation/route', {
      method: 'POST',
      body: JSON.stringify({
        start_node_id: startNodeId,
        destination_shelter_id: destinationShelterId,
        avoid_closed_roads: true
      })
    }),

  simulateRoadClosure: (edgeId: string, isClosed: boolean = true, reason: string = 'Simulated Debris Flow') =>
    request<any>('/evacuation/simulate-closure', {
      method: 'POST',
      body: JSON.stringify({ edge_id: edgeId, is_closed: isClosed, reason })
    }),

  getClosedRoads: () => request<any[]>('/evacuation/closures'),
  resetClosures: () => request<any>('/evacuation/reset-closures', { method: 'POST' }),

  // Alerts Management
  getAlerts: () => request<any[]>('/alerts'),
  previewAlert: (params: {
    hazard_type: string;
    area: string;
    risk_level: string;
    reason: string;
    action: string;
  }) => {
    const q = new URLSearchParams(params).toString();
    return request<any>(`/alerts/preview?${q}`, { method: 'POST' });
  },
  updateAlertStatus: (alertId: string, verificationStatus: string) =>
    request<any>(`/alerts/${alertId}`, {
      method: 'PATCH',
      body: JSON.stringify({ verification_status: verificationStatus })
    }),

  // End-to-End Demonstration Controls
  simulateHeavyRainfall: (payload?: {
    scenario_type?: string;
    rainfall_1h_mm?: number;
    rainfall_6h_mm?: number;
    river_level_surge_m?: number;
  }) =>
    request<any>('/demo/heavy-rainfall', {
      method: 'POST',
      body: JSON.stringify(payload || {})
    }),

  simulateRoadClosureDemo: (edgeId?: string, reason?: string) => {
    const params = new URLSearchParams({
      edge_id: edgeId || 'edge_chamoli_nandaprayag',
      reason: reason || 'Simulated Debris Flow & Rockfall across NH-07'
    }).toString();
    return request<any>(`/demo/road-closure?${params}`, { method: 'POST' });
  },

  resetDemo: () => request<any>('/demo/reset', { method: 'POST' })
};
