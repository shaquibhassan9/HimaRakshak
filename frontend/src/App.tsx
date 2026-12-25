import React, { useState, useEffect } from 'react';
import { Sidebar, NavPage } from './components/Sidebar';
import { TopNav } from './components/TopNav';
import { Dashboard } from './pages/Dashboard';
import { HazardMapPage } from './pages/HazardMapPage';
import { FloodAssessmentPage } from './pages/FloodAssessmentPage';
import { LandslideAssessmentPage } from './pages/LandslideAssessmentPage';
import { EvacuationPage } from './pages/EvacuationPage';
import { AlertsPage } from './pages/AlertsPage';
import { CommunityExposurePage } from './pages/CommunityExposurePage';
import { DataModelsPage } from './pages/DataModelsPage';
import { SettingsPage } from './pages/SettingsPage';
import { api, API_BASE_URL } from './services/api';
import { MountainSnow, Shield, AlertTriangle } from 'lucide-react';

export function App() {
  const [currentPage, setCurrentPage] = useState<NavPage>('overview');
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);
  const [selectedRegion, setSelectedRegion] = useState('Uttarakhand - All 13 Districts');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Core state from FastAPI backend
  const [assessment, setAssessment] = useState<any>(null);
  const [weather, setWeather] = useState<any>(null);
  const [mapData, setMapData] = useState<any>(null);
  const [districtRisks, setDistrictRisks] = useState<any>(null);
  const [exposure, setExposure] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [closedRoads, setClosedRoads] = useState<any[]>([]);
  const [routeData, setRouteData] = useState<any>(null);
  const [isCalculatingRoute, setIsCalculatingRoute] = useState(false);
  const [isSimulating, setIsSimulating] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<string>('Just now');

  // Load telemetry from FastAPI backend
  const loadDashboardData = async () => {
    try {
      setError(null);
      const [assessRes, weatherRes, mapRes, districtsRes, exposureRes, alertsRes, closuresRes] = await Promise.all([
        api.assessHazards(),
        api.getWeather(),
        api.getHazardMap(),
        api.getDistrictsLive().catch(() => null),
        api.getExposure(),
        api.getAlerts(),
        api.getClosedRoads()
      ]);

      setAssessment(assessRes);
      setWeather(weatherRes);
      setMapData(mapRes);
      setDistrictRisks(districtsRes);
      setExposure(exposureRes);
      setAlerts(alertsRes);
      setClosedRoads(closuresRes);
      setLastUpdated(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));

      // Compute initial default evacuation route (Chamoli -> Karnaprayag)
      try {
        const initRoute = await api.calculateRoute('vil_chamoli', 'shelter_karnaprayag_inter');
        setRouteData(initRoute);
      } catch (e) {
        console.warn('Initial route calculation notice:', e);
      }
    } catch (err: any) {
      console.error('Failed to load HimaRakshak backend data:', err);
      setError(`Unable to connect to HimaRakshak FastAPI backend at ${API_BASE_URL}. Please ensure the backend service is running and reachable.`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  // Quick Action: Simulate Heavy Cloudburst
  const handleSimulateRainfall = async () => {
    try {
      setIsSimulating(true);
      await api.simulateHeavyRainfall({
        scenario_type: 'heavy_cloudburst',
        rainfall_1h_mm: 68.0,
        rainfall_6h_mm: 155.0,
        river_level_surge_m: 2.8
      });
      await loadDashboardData();
    } catch (err) {
      console.error('Failed to simulate rainfall:', err);
    } finally {
      setIsSimulating(false);
    }
  };

  // Quick Action: Simulate Road Closure
  const handleSimulateClosure = async () => {
    try {
      setIsSimulating(true);
      await api.simulateRoadClosureDemo('edge_chamoli_nandaprayag');
      const [closures, updatedAlerts] = await Promise.all([
        api.getClosedRoads(),
        api.getAlerts()
      ]);
      setClosedRoads(closures);
      setAlerts(updatedAlerts);

      setIsCalculatingRoute(true);
      const newRoute = await api.calculateRoute('vil_chamoli', 'shelter_karnaprayag_inter');
      setRouteData(newRoute);
      setIsCalculatingRoute(false);
    } catch (err) {
      console.error('Failed to simulate road closure:', err);
      setIsCalculatingRoute(false);
    } finally {
      setIsSimulating(false);
    }
  };

  // Quick Action: Reset Simulation
  const handleReset = async () => {
    try {
      setIsSimulating(true);
      await api.resetDemo();
      await loadDashboardData();
    } catch (err) {
      console.error('Failed to reset demo:', err);
    } finally {
      setIsSimulating(false);
    }
  };

  // Route calculation handler
  const handleCalculateRoute = async (startNodeId: string, destShelterId?: string) => {
    try {
      setIsCalculatingRoute(true);
      const res = await api.calculateRoute(startNodeId, destShelterId);
      setRouteData(res);
    } catch (err) {
      console.error('Failed to calculate route:', err);
    } finally {
      setIsCalculatingRoute(false);
    }
  };

  // Road closure simulation from Evacuation page
  const handleSimulateRoadClosureExplicit = async (
    edgeId: string = 'edge_chamoli_nandaprayag',
    originNodeId?: string,
    destShelterId?: string
  ) => {
    try {
      await api.simulateRoadClosure(edgeId, true, 'Simulated debris flow / landslide blockage');
      const [closures, updatedAlerts] = await Promise.all([
        api.getClosedRoads(),
        api.getAlerts()
      ]);
      setClosedRoads(closures);
      setAlerts(updatedAlerts);

      const targetOrigin = originNodeId || routeData?.path_nodes?.[0] || 'vil_chamoli';
      setIsCalculatingRoute(true);
      const newRoute = await api.calculateRoute(targetOrigin, destShelterId);
      setRouteData(newRoute);
      setIsCalculatingRoute(false);
    } catch (err) {
      console.error('Road closure error:', err);
      setIsCalculatingRoute(false);
    }
  };

  // Reset closures handler
  const handleResetClosures = async (originNodeId?: string, destShelterId?: string) => {
    try {
      await api.resetClosures();
      setClosedRoads([]);
      const updatedAlerts = await api.getAlerts();
      setAlerts(updatedAlerts);
      const targetOrigin = originNodeId || routeData?.path_nodes?.[0] || 'vil_chamoli';
      setIsCalculatingRoute(true);
      const newRoute = await api.calculateRoute(targetOrigin, destShelterId);
      setRouteData(newRoute);
      setIsCalculatingRoute(false);
    } catch (err) {
      console.error('Failed to reset closures:', err);
      setIsCalculatingRoute(false);
    }
  };

  // Update alert status handler
  const handleUpdateAlertStatus = async (alertId: string, newStatus: string) => {
    try {
      await api.updateAlertStatus(alertId, newStatus);
      const updated = await api.getAlerts();
      setAlerts(updated);
    } catch (err) {
      console.error('Failed to update alert:', err);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B1120] text-slate-100 flex font-sans selection:bg-cyan-500 selection:text-slate-950">
      {/* 1. Persistent Sidebar Navigation */}
      <Sidebar
        currentPage={currentPage}
        onSelectPage={(page) => {
          setCurrentPage(page);
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }}
        operationalLevel={assessment?.operational_level || 'NORMAL'}
        activeAlertsCount={alerts.filter((a) => a.alert_status === 'ACTIVE').length}
        isCollapsed={isSidebarCollapsed}
        onToggleCollapse={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
        isMobileOpen={isMobileSidebarOpen}
        onCloseMobile={() => setIsMobileSidebarOpen(false)}
      />

      {/* 2. Main Content Wrapper */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Navigation Bar */}
        <TopNav
          onToggleMobileSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
          selectedRegion={selectedRegion}
          onSelectRegion={(reg) => setSelectedRegion(reg)}
          dataMode={weather?.data_mode || 'demo'}
          lastUpdated={lastUpdated}
          operationalLevel={assessment?.operational_level || 'NORMAL'}
          isSimulating={isSimulating}
          onRefresh={loadDashboardData}
          onSimulateRainfall={handleSimulateRainfall}
          onSimulateClosure={handleSimulateClosure}
          onReset={handleReset}
          activeAlerts={alerts.filter((a) => a.alert_status === 'ACTIVE')}
          onNavigate={(page) => setCurrentPage(page)}
          onUpdateAlertStatus={handleUpdateAlertStatus}
        />

        {/* Backend Connection Error Alert Banner */}
        {error && (
          <div className="bg-rose-950/90 border-b border-rose-800 px-4 py-2.5 text-xs text-rose-200">
            <div className="max-w-7xl mx-auto flex items-center justify-between">
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-rose-400" />
                <span>{error}</span>
              </div>
              <button
                onClick={loadDashboardData}
                className="rounded bg-rose-800 px-2 py-0.5 font-bold text-white hover:bg-rose-700"
              >
                Retry Connection
              </button>
            </div>
          </div>
        )}

        {/* Dynamic Page Content Viewport */}
        <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 pt-6">
          {loading ? (
            <div className="flex h-96 items-center justify-center">
              <div className="flex flex-col items-center gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-cyan-500 border-t-transparent" />
                <span className="font-mono text-xs text-slate-400">
                  Initializing HimaRakshak Multi-Hazard Telemetry Engine...
                </span>
              </div>
            </div>
          ) : (
            <>
              {currentPage === 'overview' && (
                <Dashboard
                  assessment={assessment}
                  weather={weather}
                  mapData={mapData}
                  districtRisks={districtRisks}
                  exposure={exposure}
                  alerts={alerts}
                  onNavigate={(page) => setCurrentPage(page)}
                  onSimulateRainfall={handleSimulateRainfall}
                  onSimulateClosure={handleSimulateClosure}
                  onReset={handleReset}
                  onUpdateAlertStatus={handleUpdateAlertStatus}
                />
              )}

              {currentPage === 'map' && (
                <HazardMapPage
                  operationalLevel={assessment?.operational_level || 'NORMAL'}
                  mapData={mapData}
                  districtRisks={districtRisks}
                  exposure={exposure}
                  onNavigate={(page) => setCurrentPage(page)}
                />
              )}

              {currentPage === 'flood' && (
                <FloodAssessmentPage currentWeather={weather} />
              )}

              {currentPage === 'landslide' && (
                <LandslideAssessmentPage currentWeather={weather} />
              )}

              {currentPage === 'evacuation' && (
                <EvacuationPage
                  locations={mapData?.locations?.features || []}
                  shelters={mapData?.shelters?.features || []}
                  routeData={routeData}
                  closedRoads={closedRoads}
                  mapData={mapData}
                  districtRisks={districtRisks}
                  isCalculating={isCalculatingRoute}
                  onCalculateRoute={handleCalculateRoute}
                  onSimulateRoadClosure={handleSimulateRoadClosureExplicit}
                  onResetClosures={handleResetClosures}
                />
              )}

              {currentPage === 'alerts' && (
                <AlertsPage
                  alerts={alerts}
                  onUpdateStatus={handleUpdateAlertStatus}
                  onPreviewDraft={api.previewAlert}
                />
              )}

              {currentPage === 'exposure' && (
                <CommunityExposurePage
                  exposure={exposure}
                  operationalLevel={assessment?.operational_level || 'NORMAL'}
                  mapData={mapData}
                  onNavigate={(page) => setCurrentPage(page)}
                />
              )}

              {currentPage === 'models' && <DataModelsPage />}

              {currentPage === 'settings' && (
                <SettingsPage
                  selectedRegion={selectedRegion}
                  onSelectRegion={(reg) => setSelectedRegion(reg)}
                  dataMode={weather?.data_mode || 'demo'}
                  onResetDemo={handleReset}
                  isSimulating={isSimulating}
                />
              )}
            </>
          )}
        </main>

        {/* Command Center Footer & Mandated Safety Disclaimer */}
        <footer className="border-t border-[#1E293B] bg-[#070C18] py-6 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-slate-400">
            <div className="flex items-center gap-2">
              <div className="h-6 w-6 rounded-lg bg-cyan-950 border border-cyan-800 flex items-center justify-center text-cyan-400">
                <MountainSnow className="h-3.5 w-3.5" />
              </div>
              <span className="font-mono font-bold text-white">HimaRakshak Multi-Hazard EWS</span>
              <span className="text-slate-600">|</span>
              <span className="text-slate-400">Predict Danger. Find Safety. Protect Lives.</span>
            </div>

            <div className="flex items-center gap-2 text-center md:text-right text-[11px] font-mono text-slate-400">
              <span>Study Corridor: Chamoli (Alaknanda Basin)</span>
              <span className="text-slate-600">•</span>
              <span className="text-amber-400/90 font-sans">
                Follow official District Disaster Management Authority (DDMA) instructions
              </span>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}
