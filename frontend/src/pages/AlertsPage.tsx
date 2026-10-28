import React, { useState } from 'react';
import { Bell, ShieldAlert, CheckCircle, Clock, Eye, AlertTriangle, Plus } from 'lucide-react';
import { RiskBadge } from '../components/RiskBadge';

interface AlertsPageProps {
  alerts: any[];
  onUpdateStatus: (alertId: string, status: string) => void;
  onPreviewDraft: (params: any) => void;
}

export const AlertsPage: React.FC<AlertsPageProps> = ({
  alerts,
  onUpdateStatus,
  onPreviewDraft
}) => {
  const [selectedAlert, setSelectedAlert] = useState<any>(null);

  return (
    <div className="space-y-6 pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-black text-white font-mono tracking-tight">
              Emergency Alerts & Warning Command Desk
            </h2>
            <span className="rounded bg-rose-950 px-2 py-0.5 font-mono text-[10px] font-bold text-rose-300 border border-rose-800">
              CAP 1.2 Protocol
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Common Alerting Protocol (CAP) drafting, multi-hazard review, and verification lifecycle for emergency operations.
          </p>
        </div>

        <div className="rounded border border-amber-800/80 bg-amber-950/40 px-3 py-1.5 text-[11px] font-mono text-amber-300">
          DEMONSTRATION DISASTER DESK • SIH 2026
        </div>
      </div>

      {/* Alerts Table / Feed */}
      <div className="space-y-4">
        {alerts.map((alert) => (
          <div
            key={alert.alert_id}
            className="rounded-2xl border border-[#1E293B] bg-[#141D2E] p-5 shadow-lg transition-all hover:border-slate-700"
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800/70 pb-3">
              <div className="flex items-center gap-3">
                <RiskBadge level={alert.risk_category} size="md" />
                <div>
                  <h4 className="font-bold text-white text-base">
                    {alert.geographic_area}
                  </h4>
                  <span className="text-[11px] font-mono text-slate-400">
                    ID: {alert.alert_id} • Hazard: {alert.hazard_type}
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <span
                  className={`rounded-full px-2.5 py-1 text-xs font-mono font-bold uppercase ${
                    alert.verification_status === 'PUBLISHED'
                      ? 'bg-rose-950 text-rose-300 border border-rose-700'
                      : alert.verification_status === 'APPROVED'
                      ? 'bg-cyan-950 text-cyan-300 border border-cyan-700'
                      : 'bg-slate-800 text-slate-300 border border-slate-700'
                  }`}
                >
                  {alert.verification_status}
                </span>

                <button
                  onClick={() => setSelectedAlert(alert)}
                  className="inline-flex items-center gap-1 rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-700"
                >
                  <Eye className="h-3.5 w-3.5" />
                  <span>Preview CAP</span>
                </button>
              </div>
            </div>

            <div className="mt-4 grid grid-cols-1 md:grid-cols-12 gap-4 text-xs">
              <div className="md:col-span-7">
                <span className="font-semibold text-slate-400 uppercase text-[10px] tracking-wider font-mono">
                  Trigger Assessment & Reason:
                </span>
                <p className="mt-1 text-slate-200 leading-relaxed">{alert.reason}</p>
              </div>

              <div className="md:col-span-5 rounded-lg bg-slate-950/70 p-3 border border-slate-800">
                <span className="font-semibold text-amber-300 uppercase text-[10px] tracking-wider font-mono">
                  Recommended Public Action:
                </span>
                <p className="mt-1 text-slate-300 leading-relaxed">
                  {alert.recommended_action}
                </p>
              </div>
            </div>

            {/* Lifecycle Action Buttons */}
            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-3 text-xs">
              <span className="text-[11px] text-slate-500 font-mono">
                Source: {alert.source}
              </span>

              <div className="flex items-center gap-2">
                {alert.verification_status === 'DRAFT' && (
                  <button
                    onClick={() => onUpdateStatus(alert.alert_id, 'APPROVED')}
                    className="rounded bg-cyan-700 px-3 py-1.5 font-bold text-white hover:bg-cyan-600 shadow"
                  >
                    Approve Draft
                  </button>
                )}
                {alert.verification_status === 'APPROVED' && (
                  <button
                    onClick={() => onUpdateStatus(alert.alert_id, 'PUBLISHED')}
                    className="rounded bg-rose-600 px-3 py-1.5 font-bold text-white hover:bg-rose-500 shadow"
                  >
                    Publish to Monitored Sectors
                  </button>
                )}
                {alert.verification_status === 'PUBLISHED' && (
                  <button
                    onClick={() => onUpdateStatus(alert.alert_id, 'RESOLVED')}
                    className="rounded bg-emerald-700 px-3 py-1.5 font-bold text-white hover:bg-emerald-600 shadow"
                  >
                    Mark Threat Resolved
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* CAP Preview Modal */}
      {selectedAlert && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
          <div className="w-full max-w-xl rounded-2xl border border-[#1E293B] bg-[#141D2E] p-6 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <div className="flex items-center gap-2">
                <ShieldAlert className="h-5 w-5 text-rose-400" />
                <h4 className="font-bold text-white text-base">
                  Common Alerting Protocol (CAP XML/JSON) Inspection
                </h4>
              </div>
              <button
                onClick={() => setSelectedAlert(null)}
                className="text-slate-400 hover:text-white font-bold"
              >
                ✕
              </button>
            </div>

            <div className="mt-4 rounded-lg bg-slate-950 p-4 font-mono text-xs text-slate-300 space-y-1.5 border border-slate-800 overflow-x-auto">
              <div className="text-cyan-400">{`<?xml version="1.0" encoding="UTF-8"?>`}</div>
              <div className="text-slate-400">{`<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">`}</div>
              <div className="pl-4">{`<identifier>${selectedAlert.alert_id}</identifier>`}</div>
              <div className="pl-4">{`<sender>himarakshak.uk.gov.in</sender>`}</div>
              <div className="pl-4">{`<status>Actual (Demo)</status>`}</div>
              <div className="pl-4">{`<msgType>Alert</msgType>`}</div>
              <div className="pl-4">{`<scope>Public</scope>`}</div>
              <div className="pl-4 text-slate-400">{`<info>`}</div>
              <div className="pl-8">{`<category>Geo / Met</category>`}</div>
              <div className="pl-8">{`<event>${selectedAlert.hazard_type}</event>`}</div>
              <div className="pl-8">{`<urgency>Immediate</urgency>`}</div>
              <div className="pl-8">{`<severity>${selectedAlert.risk_category}</severity>`}</div>
              <div className="pl-8">{`<headline>${selectedAlert.hazard_type} Advisory for ${selectedAlert.geographic_area}</headline>`}</div>
              <div className="pl-8">{`<description>${selectedAlert.reason}</description>`}</div>
              <div className="pl-8">{`<instruction>${selectedAlert.recommended_action}</instruction>`}</div>
              <div className="pl-8">{`<areaDesc>${selectedAlert.geographic_area}</areaDesc>`}</div>
              <div className="pl-4 text-slate-400">{`</info>`}</div>
              <div className="text-slate-400">{`</alert>`}</div>
            </div>

            <div className="mt-5 flex justify-end">
              <button
                onClick={() => setSelectedAlert(null)}
                className="rounded-lg bg-slate-800 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-700"
              >
                Close CAP Viewer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
