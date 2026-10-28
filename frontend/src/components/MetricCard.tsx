import React from 'react';
import { LucideIcon } from 'lucide-react';
import { RiskBadge } from './RiskBadge';

interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  subtitle?: string;
  riskCategory?: string;
  icon: LucideIcon;
  iconColor?: string;
  dataMode?: string;
  updateTime?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  unit,
  subtitle,
  riskCategory,
  icon: Icon,
  iconColor = 'text-cyan-400',
  dataMode = 'demo',
  updateTime
}) => {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-[#1E293B] bg-[#141D2E] p-4 shadow-lg transition-all hover:border-slate-700">
      {/* Header */}
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-400">{title}</span>
        <div className={`rounded-lg bg-slate-800/80 p-2 ${iconColor}`}>
          <Icon className="h-4 w-4" />
        </div>
      </div>

      {/* Main Metric Value */}
      <div className="mt-3 flex items-baseline gap-2">
        <span className="font-mono text-2xl font-bold tracking-tight text-white">{value}</span>
        {unit && <span className="text-xs font-mono text-slate-400">{unit}</span>}
      </div>

      {/* Risk Badge / Subtitle */}
      <div className="mt-2 flex items-center justify-between">
        {riskCategory ? (
          <RiskBadge level={riskCategory} size="sm" />
        ) : subtitle ? (
          <span className="text-xs text-slate-400">{subtitle}</span>
        ) : null}

        {/* Data mode & freshness pill */}
        <div className="flex items-center gap-1.5 text-[10px] font-mono text-slate-500">
          <span
            className={`rounded px-1.5 py-0.5 uppercase ${
              dataMode === 'live'
                ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                : 'bg-amber-950/60 text-amber-400 border border-amber-800/60'
            }`}
          >
            {dataMode}
          </span>
          {updateTime && <span>{updateTime}</span>}
        </div>
      </div>
    </div>
  );
};
