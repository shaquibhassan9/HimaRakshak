import React, { useState } from 'react';
import { Bell, ShieldAlert, CheckCircle, AlertTriangle, Eye, Send } from 'lucide-react';
import { RiskBadge } from './RiskBadge';

interface AlertItem {
  alert_id: string;
  created_at: string;
  hazard_type: string;
  geographic_area: string;
  risk_category: string;
  source: string;
  reason: string;
  recommended_action: string;
  verification_status: string;
  alert_status: string;
  data_mode: string;
  is_simulated: boolean;
}

interface AlertPanelProps {
  alerts: AlertItem[];
  onUpdateStatus?: (alertId: string, newStatus: string) => void;
  maxDisplay?: number;
}

export const AlertPanel: React.FC<AlertPanelProps> = ({
  alerts,
  onUpdateStatus,
  maxDisplay = 3
}) => {
  const [selectedAlert, setSelectedAlert] = useState<AlertItem | null>(null);

  const displayList = alerts.slice(0, maxDisplay);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-lg backdrop-blur-sm">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-rose-950/60 p-1.5 text-rose-400 border border-rose-800/60">
            <Bell className="h-4 w-4" />
          </div>
          <h3 className="font-bold text-white text-sm">Disaster Advisories & Alerts</h3>
        </div>
        <span className="font-mono text-xs text-slate-400">
          Active: <strong className="text-white">{alerts.length}</strong>
        </span>
      </div>

      <div className="mt-3 space-y-3">
        {displayList.length === 0 ? (
          <div className="py-6 text-center text-xs text-slate-500">
            No active emergency alerts. All monitored basins normal.
          </div>
        ) : (
          displayList.map((alert) => (
            <div
              key={alert.alert_id}
              className="rounded-lg border border-slate-800/90 bg-slate-950/60 p-3 transition-colors hover:border-slate-700"
            >
              <div className="flex flex-wrap items-center justify-between gap-1.5">
                <div className="flex items-center gap-2">
                  <RiskBadge level={alert.risk_category} size="sm" />
                  <span className="font-mono text-xs font-bold text-white">
                    {alert.geographic_area}
                  </span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span
                    className={`rounded px-1.5 py-0.5 font-mono text-[10px] font-bold uppercase ${
                      alert.verification_status === 'PUBLISHED'
                        ? 'bg-rose-950 text-rose-300 border border-rose-800'
                        : alert.verification_status === 'APPROVED'
                        ? 'bg-cyan-950 text-cyan-300 border border-cyan-800'
                        : 'bg-slate-800 text-slate-400 border border-slate-700'
                    }`}
                  >
                    {alert.verification_status}
                  </span>
                  <span
                    className={`rounded px-1.5 py-0.5 text-[9px] font-mono font-bold border ${
                      alert.data_mode === 'live'
                        ? 'bg-emerald-950/70 text-emerald-300 border-emerald-700/70'
                        : 'bg-amber-950/60 text-amber-400 border-amber-900/60'
                    }`}
                  >
                    {alert.data_mode === 'live' ? 'LIVE' : 'DEMO'}
                  </span>
                </div>
              </div>

              <p className="mt-2 text-xs text-slate-300 leading-relaxed">{alert.reason}</p>

              <div className="mt-2 rounded bg-slate-900/80 p-2 text-xs text-slate-400 border-l-2 border-amber-500">
                <strong className="text-amber-300">Action: </strong>
                {alert.recommended_action}
              </div>

              {/* Status workflow controls */}
              <div className="mt-3 flex items-center justify-between border-t border-slate-900 pt-2 text-[11px]">
                <span className="font-mono text-slate-500">{alert.alert_id}</span>
                <div className="flex items-center gap-1.5">
                  {alert.verification_status === 'DRAFT' && onUpdateStatus && (
                    <button
                      onClick={() => onUpdateStatus(alert.alert_id, 'APPROVED')}
                      className="rounded bg-cyan-900/60 px-2 py-0.5 text-[10px] font-semibold text-cyan-300 border border-cyan-700/60 hover:bg-cyan-800"
                    >
                      Approve Draft
                    </button>
                  )}
                  {alert.verification_status === 'APPROVED' && onUpdateStatus && (
                    <button
                      onClick={() => onUpdateStatus(alert.alert_id, 'PUBLISHED')}
                      className="rounded bg-rose-900/60 px-2 py-0.5 text-[10px] font-semibold text-rose-300 border border-rose-700/60 hover:bg-rose-800"
                    >
                      Publish Alert
                    </button>
                  )}
                  {alert.verification_status === 'PUBLISHED' && onUpdateStatus && (
                    <button
                      onClick={() => onUpdateStatus(alert.alert_id, 'RESOLVED')}
                      className="rounded bg-emerald-900/60 px-2 py-0.5 text-[10px] font-semibold text-emerald-300 border border-emerald-700/60 hover:bg-emerald-800"
                    >
                      Mark Resolved
                    </button>
                  )}
                  <button
                    onClick={() => setSelectedAlert(alert)}
                    className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-0.5 text-[10px] text-slate-300 hover:bg-slate-700"
                  >
                    <Eye className="h-3 w-3" />
                    <span>View CAP</span>
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Common Alerting Protocol (CAP) Preview Modal */}
      {selectedAlert && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-xl border border-slate-700 bg-slate-900 p-6 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center gap-2">
                <ShieldAlert className="h-5 w-5 text-rose-400" />
                <h4 className="font-bold text-white text-base">
                  Common Alerting Protocol (CAP) Preview
                </h4>
              </div>
              <button
                onClick={() => setSelectedAlert(null)}
                className="text-slate-400 hover:text-white font-bold"
              >
                ✕
              </button>
            </div>

            <div className="mt-4 space-y-3 font-mono text-xs">
              <div className="rounded bg-slate-950 p-2.5 text-slate-300 border border-slate-800">
                <span className="text-slate-500">HEADLINE: </span>
                <span className="text-rose-400 font-bold">
                  {selectedAlert.hazard_type} EMERGENCY ADVISORY [{selectedAlert.risk_category}]
                </span>
                <br />
                <span className="text-slate-500">AREA: </span>
                <span className="text-white">{selectedAlert.geographic_area}</span>
                <br />
                <span className="text-slate-500">IDENTIFIER: </span>
                <span className="text-cyan-400">{selectedAlert.alert_id}</span>
                <br />
                <span className="text-slate-500">STATUS: </span>
                <span className="text-amber-400">{selectedAlert.verification_status}</span>
              </div>

              <div>
                <span className="text-slate-400 font-sans font-semibold">Description:</span>
                <p className="mt-1 font-sans text-xs text-slate-200">{selectedAlert.reason}</p>
              </div>

              <div>
                <span className="text-slate-400 font-sans font-semibold">Instruction:</span>
                <p className="mt-1 font-sans text-xs text-amber-300 bg-amber-950/40 p-2 rounded border border-amber-900/60">
                  {selectedAlert.recommended_action}
                </p>
              </div>

              <div className="rounded border border-amber-800/60 bg-amber-950/40 p-2 text-[10px] text-amber-300">
                NOTICE: College hackathon prototype simulation. Do not broadcast to public media.
              </div>
            </div>

            <div className="mt-5 flex justify-end">
              <button
                onClick={() => setSelectedAlert(null)}
                className="rounded-lg bg-slate-800 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-700"
              >
                Close Preview
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
