'use client';

import { useEffect, useState } from 'react';
import { fetchV5Status, V5Status } from '@/lib/api';

export function V5SovereignPanel() {
  const [status, setStatus] = useState<V5Status | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchV5Status();
        setStatus(data);
      } catch (err) {
        console.error("Failed to load V5 status", err);
      } finally {
        setLoading(false);
      }
    }
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, []);

  if (loading) return <div className="p-4 bg-gray-900 rounded-lg animate-pulse h-48" />;
  if (!status) return null;

  const { realms } = status;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* God Realm: Sovereignty */}
      <div className="p-4 bg-gray-900 rounded-xl border border-yellow-500/20 shadow-lg shadow-yellow-500/5">
        <div className="flex justify-between items-start mb-4">
          <h3 className="text-yellow-500 font-bold uppercase tracking-wider text-xs">God Realm</h3>
          <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${realms.god.sovereignty.verified ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
            {realms.god.sovereignty.verified ? 'VERIFIED' : 'TAMPERED'}
          </span>
        </div>
        <div className="text-2xl font-mono text-white mb-1">{realms.god.sovereignty.fingerprint}</div>
        <p className="text-gray-500 text-xs italic mb-4">Hardware Fingerprint (ZK-PoA)</p>
        
        {/* Auditor Alerts */}
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <div className={`w-1.5 h-1.5 rounded-full ${realms.god.sovereignty.auditor_status === 'ACTIVE' ? 'bg-green-500' : 'bg-red-500'}`} />
            <span className="text-[10px] text-gray-400 uppercase font-bold">L0 Auditor: {realms.god.sovereignty.auditor_status}</span>
          </div>
          {realms.god.sovereignty.recent_alerts?.length > 0 && (
            <div className="mt-2 p-2 bg-black/40 rounded border border-red-500/10">
              {realms.god.sovereignty.recent_alerts.map((alert: any, i: number) => (
                <div key={i} className="text-[9px] text-red-400 flex justify-between">
                  <span>{alert.type} ({alert.agent})</span>
                  <span className="text-gray-600">{new Date(alert.at).toLocaleTimeString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* System Realm: Resonance */}
      <div className="p-4 bg-gray-900 rounded-xl border border-cyan-500/20 shadow-lg shadow-cyan-500/5">
        <div className="flex justify-between items-start mb-4">
          <h3 className="text-cyan-500 font-bold uppercase tracking-wider text-xs">System Realm</h3>
          <span className="text-cyan-400 text-[10px] font-mono">{realms.system.pulsar.context_load?.toFixed(4) || '0.0000'} Load</span>
        </div>
        <div className="flex items-end gap-2 mb-1">
          <div className="text-2xl font-bold text-white uppercase">{realms.user.economy.resonance_mode}</div>
          <div className="text-cyan-400 text-sm pb-1 font-mono">{realms.user.economy.tokens.toFixed(1)} tkn</div>
        </div>
        <div className="w-full bg-gray-800 h-1 rounded-full overflow-hidden">
          <div className="bg-cyan-500 h-full transition-all duration-1000" style={{ width: `${(realms.user.economy.tokens / 10) * 100}%` }} />
        </div>
      </div>

      {/* User Realm: Economy */}
      <div className="p-4 bg-gray-900 rounded-xl border border-green-500/20 shadow-lg shadow-green-500/5">
        <div className="flex justify-between items-start mb-4">
          <h3 className="text-green-500 font-bold uppercase tracking-wider text-xs">User Realm</h3>
          <span className="text-green-400 text-[10px] font-bold">ACTIVE</span>
        </div>
        <div className="text-2xl font-mono text-white mb-1">{realms.user.economy.eu_balance.toFixed(2)} EU</div>
        <p className="text-gray-500 text-xs italic">Energy Unit Balance (Nectar)</p>
      </div>
    </div>
  );
}
