import React from 'react';
import {
  MountainSnow,
  Brain,
  Compass,
  Database,
  Layers,
  ShieldCheck,
  AlertTriangle,
  FileText
} from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-16">
      {/* Hero Header */}
      <div className="border-b border-slate-800 pb-6">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-950 text-cyan-400 border border-cyan-800">
            <MountainSnow className="h-7 w-7" />
          </div>
          <div>
            <h1 className="text-2xl font-black text-white font-mono tracking-tight">
              About Project HimaRakshak
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              AI-Powered Multi-Hazard Early Warning & Dynamic Evacuation System for India's Hilly Regions
            </p>
          </div>
        </div>
      </div>

      {/* College SIH Project Scope */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-6 shadow-lg backdrop-blur-sm space-y-3">
        <h3 className="text-base font-bold text-white flex items-center gap-2">
          <ShieldCheck className="h-5 w-5 text-cyan-400" />
          <span>Smart India Hackathon (SIH) Prototype Scope</span>
        </h3>
        <p className="text-xs text-slate-300 leading-relaxed">
          <strong>HimaRakshak</strong> is designed to address the catastrophic vulnerability of India's Himalayan corridors (starting with the representative Alaknanda & Mandakini basins in Chamoli and Rudraprayag, Uttarakhand). In high-altitude terrain, flash floods triggered by cloudbursts and landslides caused by slope pore-pressure saturation frequently sever single-artery national highways (such as NH-07 and NH-107), isolating communities and relief workers.
        </p>
        <p className="text-xs text-slate-300 leading-relaxed">
          HimaRakshak bridges this gap by unifying hydro-meteorological forecasting with geotechnical slope mechanics, explainable machine learning (SHAP), and dynamic graph-theoretic evacuation routing.
        </p>
      </div>

      {/* System Architecture */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Machine Learning Architecture */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-5 shadow-lg space-y-3">
          <div className="flex items-center gap-2 text-cyan-400">
            <Brain className="h-5 w-5" />
            <h4 className="font-bold text-white text-sm">Dual AI Prediction Engine</h4>
          </div>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>Flash-Flood Classifier:</strong> XGBoost Gradient Boosted Trees trained on catchment rainfall accumulation windows (1h, 3h, 6h, 24h), river stage heights, surge rates, and valley elevations. Achieves <strong>91.3% ROC-AUC</strong> and <strong>85.1% Recall</strong> on held-out tests.
          </p>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>Landslide Trigger Predictor:</strong> XGBoost model distinguishing between static terrain susceptibility (slope gradients &gt;30°, curvature, historical scars) and dynamic rainfall triggers (7-day antecedent saturation + cloudburst bursts). Achieves <strong>93.5% ROC-AUC</strong> and <strong>89.9% Recall</strong>.
          </p>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>SHAP Explainability:</strong> Integrates TreeExplainer to compute exact feature attribution values so emergency officers understand why an advisory was generated.
          </p>
        </div>

        {/* Dynamic Evacuation & GIS Engine */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-5 shadow-lg space-y-3">
          <div className="flex items-center gap-2 text-emerald-400">
            <Compass className="h-5 w-5" />
            <h4 className="font-bold text-white text-sm">Dynamic Evacuation Routing</h4>
          </div>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>NetworkX Graph Topology:</strong> Represents road intersections as vertices and highway segments as edges with multi-hazard weighted impedance:
            <code className="block rounded bg-slate-950 p-2 mt-1 font-mono text-[11px] text-cyan-300 border border-slate-800">
              cost = travel_time * (1 + 2.0*flood_hazard + 2.5*landslide_hazard)
            </code>
          </p>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>Dynamic Choke Point Detours:</strong> When a road segment is blocked by rockfall or submersion, the system excludes that edge and computes safe alternatives (such as the MDR-27 Pokhari ridge bypass).
          </p>
          <p className="text-xs text-slate-300 leading-relaxed">
            - <strong>NO SAFE ROUTE Protocol:</strong> If all outward valley roads are severed, the system issues vertical evacuation instructions to high-elevation bedrock havens and SDRF emergency radio frequencies.
          </p>
        </div>
      </div>

      {/* Data Sources and Integration */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-5 shadow-lg space-y-3">
        <div className="flex items-center gap-2 text-amber-400">
          <Database className="h-5 w-5" />
          <h4 className="font-bold text-white text-sm">Data Feeds & Integrations</h4>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-slate-300">
          <div className="rounded bg-slate-950 p-3 border border-slate-800">
            <strong className="text-white">Google Maps Platform Weather API:</strong> Live current conditions and 6-hour precipitation forecasts via backend environment variables (<code className="text-cyan-400 font-mono">GOOGLE_WEATHER_API_KEY</code>).
          </div>
          <div className="rounded bg-slate-950 p-3 border border-slate-800">
            <strong className="text-white">Local Demonstration Mode:</strong> High-fidelity calibrated fallback datasets ensuring judges and evaluators can test complete workflows without active external API billing.
          </div>
          <div className="rounded bg-slate-950 p-3 border border-slate-800">
            <strong className="text-white">Central Water Commission (CWC) Telemetry:</strong> Simulated Alaknanda and Mandakini hydro-gauge telemetry stations.
          </div>
          <div className="rounded bg-slate-950 p-3 border border-slate-800">
            <strong className="text-white">OpenStreetMap (OSM) / GeoJSON:</strong> Real road alignments and topographic coordinates for Uttarakhand's Chamoli corridor.
          </div>
        </div>
      </div>

      {/* Limitations and Disclaimers */}
      <div className="rounded-xl border border-amber-800/80 bg-amber-950/30 p-5 space-y-2 text-xs text-amber-200">
        <div className="flex items-center gap-2 font-bold text-amber-300">
          <AlertTriangle className="h-4 w-4" />
          <span>Operational Constraints & Legal Disclaimer</span>
        </div>
        <p className="leading-relaxed">
          HimaRakshak is a college hackathon prototype created for Smart India Hackathon. Predictions and route recommendations are decision-support outputs and do not supersede official statutory directives issued by the National Disaster Management Authority (NDMA), Uttarakhand State Disaster Management Authority (USDMA), or District Magistrates.
        </p>
      </div>
    </div>
  );
};
