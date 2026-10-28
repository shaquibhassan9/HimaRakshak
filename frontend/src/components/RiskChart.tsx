import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid
} from 'recharts';

interface RiskChartProps {
  rainfallAccumulations?: {
    rainfall_1h_mm?: number;
    rainfall_3h_mm?: number;
    rainfall_6h_mm?: number;
    rainfall_24h_mm?: number;
  };
  contributingFeatures?: Array<{
    feature: string;
    label: string;
    value: number;
    importance: number;
    direction: string;
  }>;
}

export const RiskChart: React.FC<RiskChartProps> = ({
  rainfallAccumulations,
  contributingFeatures
}) => {
  // Format rainfall timeline data
  const rainfallData = [
    { window: '1-Hour', rain: rainfallAccumulations?.rainfall_1h_mm || 6.5 },
    { window: '3-Hour', rain: rainfallAccumulations?.rainfall_3h_mm || 14.2 },
    { window: '6-Hour', rain: rainfallAccumulations?.rainfall_6h_mm || 24.8 },
    { window: '24-Hour', rain: rainfallAccumulations?.rainfall_24h_mm || 48.0 }
  ];

  // Format SHAP / feature importances data
  const shapData = (contributingFeatures || []).slice(0, 5).map((f) => ({
    name: f.label.length > 20 ? f.label.slice(0, 18) + '...' : f.label,
    impact: Math.round(f.importance * 100) / 100,
    direction: f.direction
  }));

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {/* Rainfall Accumulations Chart */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-lg">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <span className="text-xs font-bold text-slate-300">Precipitation Accumulation</span>
          <span className="text-[10px] font-mono text-cyan-400">Rain Gauges (mm)</span>
        </div>
        <div className="h-44 w-full pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rainfallData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="window" stroke="#64748b" tick={{ fontSize: 11 }} />
              <YAxis stroke="#64748b" tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
              />
              <Bar dataKey="rain" fill="#38bdf8" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* SHAP Explainability Feature Importance Chart */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-lg">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <span className="text-xs font-bold text-slate-300">SHAP Contributing Factors</span>
          <span className="text-[10px] font-mono text-rose-400">Risk Weight</span>
        </div>
        <div className="h-44 w-full pt-2">
          {shapData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={shapData}
                layout="vertical"
                margin={{ top: 5, right: 20, left: 35, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" stroke="#64748b" tick={{ fontSize: 11 }} />
                <YAxis dataKey="name" type="category" stroke="#94a3b8" tick={{ fontSize: 10 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                />
                <Bar dataKey="impact" fill="#f43f5e" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-full items-center justify-center text-xs text-slate-500">
              Run hazard prediction to view SHAP factor importances.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
