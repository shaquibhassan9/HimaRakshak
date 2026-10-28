import React from 'react';

export type RiskLevel = 'NORMAL' | 'WATCH' | 'WARNING' | 'CRITICAL' | 'Low' | 'Moderate' | 'High' | 'Critical';

interface RiskBadgeProps {
  level: RiskLevel | string;
  size?: 'sm' | 'md' | 'lg';
  showPulse?: boolean;
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ level, size = 'md', showPulse = true }) => {
  const norm = level ? level.toUpperCase() : 'NORMAL';

  let colorClasses = 'bg-emerald-950/80 text-emerald-300 border-emerald-700/60';
  let pulseDotColor = 'bg-emerald-400';

  if (norm === 'CRITICAL') {
    colorClasses = 'bg-rose-950/90 text-rose-300 border-rose-600/80 shadow-[0_0_12px_rgba(244,63,94,0.35)]';
    pulseDotColor = 'bg-rose-400';
  } else if (norm === 'WARNING' || norm === 'HIGH') {
    colorClasses = 'bg-amber-950/80 text-amber-300 border-amber-600/70 shadow-[0_0_10px_rgba(245,158,11,0.25)]';
    pulseDotColor = 'bg-amber-400';
  } else if (norm === 'WATCH' || norm === 'MODERATE') {
    colorClasses = 'bg-yellow-950/70 text-yellow-300 border-yellow-600/60';
    pulseDotColor = 'bg-yellow-400';
  }

  const sizeClasses = {
    sm: 'px-2 py-0.5 text-[10px]',
    md: 'px-2.5 py-1 text-xs',
    lg: 'px-3.5 py-1.5 text-sm font-bold'
  }[size];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border font-mono font-semibold uppercase tracking-wider backdrop-blur-sm ${sizeClasses} ${colorClasses}`}
    >
      {showPulse && (
        <span className="relative flex h-2 w-2">
          {norm === 'CRITICAL' && (
            <span
              className={`absolute inline-flex h-full w-full animate-ping rounded-full opacity-75 ${pulseDotColor}`}
            />
          )}
          <span className={`relative inline-flex h-2 w-2 rounded-full ${pulseDotColor}`} />
        </span>
      )}
      {norm}
    </span>
  );
};
