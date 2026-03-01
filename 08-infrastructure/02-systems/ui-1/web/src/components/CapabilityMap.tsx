'use client';

import { useEffect, useState } from 'react';
import { cn } from '@/lib/utils';
import { Capability, CapabilityMap as CapabilityMapType } from '@/lib/api';

interface CapabilityMapProps {
  className?: string;
}

const LAYER_COLORS: Record<string, string> = {
  'L-2': 'bg-rose-500/10 border-rose-500/20 text-rose-400',
  'L-1': 'bg-purple-500/10 border-purple-500/20 text-purple-400',
  'L0': 'bg-cyan-500/10 border-cyan-500/20 text-cyan-400',
  'L1': 'bg-amber-500/10 border-amber-500/20 text-amber-400',
  'L2': 'bg-indigo-500/10 border-indigo-500/20 text-indigo-400',
  'L3': 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400',
  'L4': 'bg-slate-500/10 border-slate-500/20 text-slate-400',
};

const LAYER_LABELS: Record<string, string> = {
  'L-2': 'Origin',
  'L-1': 'Philosophy',
  'L0': 'Heaven',
  'L1': 'Vision',
  'L2': 'Govern',
  'L3': 'Execute',
  'L4': 'Operate',
};

export function CapabilityMap({ className }: CapabilityMapProps) {
  const [data, setData] = useState<CapabilityMapType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedCap, setSelectedCap] = useState<Capability | null>(null);
  const [evidence, setEvidence] = useState<any | null>(null);
  const [evidenceLoading, setEvidenceLoading] = useState(false);

  useEffect(() => {
    async function loadData() {
      try {
        const response = await fetch('http://localhost:8000/api/system/capabilities');
        if (!response.ok) throw new Error('Failed to load capabilities');
        const result = await response.json();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  useEffect(() => {
    if (selectedCap) {
      setEvidenceLoading(true);
      setEvidence(null);
      fetch(`http://localhost:8000/api/governance/evidence/${selectedCap.id}`)
        .then(res => res.json())
        .then(res => {
          if (res.status === 'success') setEvidence(res.data);
        })
        .catch(err => console.error('Evidence Load Failed:', err))
        .finally(() => setEvidenceLoading(false));
    }
  }, [selectedCap]);

  if (loading) {
    return (
      <div className={cn('bg-[#0a0a0f] border border-white/5 rounded-3xl p-8 min-h-[400px] flex items-center justify-center', className)}>
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 border-4 border-cyan-500/20 border-t-cyan-500 rounded-full animate-spin"></div>
          <p className="text-cyan-500 font-black uppercase tracking-widest text-xs">Tracing Neural Pathways...</p>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className={cn('bg-[#0a0a0f] border border-rose-500/20 rounded-3xl p-8', className)}>
        <p className="text-rose-500 font-bold">Neural Link Broken: {error || 'No Data'}</p>
      </div>
    );
  }

  const layers = ['L-2', 'L-1', 'L0', 'L1', 'L2', 'L3', 'L4'];

  return (
    <div className={cn('relative', className)}>
      <div className="grid grid-cols-1 gap-8">
        {layers.map((layer) => {
          const caps = data.capabilities[layer] || [];
          if (caps.length === 0) return null;

          return (
            <div key={layer} className="space-y-4">
              <div className="flex items-center gap-4">
                <div className={cn("px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border", LAYER_COLORS[layer])}>
                  {layer} | {LAYER_LABELS[layer]}
                </div>
                <div className="h-px flex-1 bg-white/5"></div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {caps.map((cap) => {
                  const isRealized = (cap as any).status === 'REALIZED';
                  
                  return (
                    <button
                      key={cap.id}
                      onClick={() => setSelectedCap(cap)}
                      className={cn(
                        "group p-5 rounded-2xl border text-left transition-all duration-300 relative overflow-hidden",
                        "hover:scale-[1.02] hover:shadow-[0_0_30px_rgba(0,245,212,0.05)]",
                        selectedCap?.id === cap.id 
                          ? "bg-cyan-500/10 border-cyan-500/40" 
                          : "bg-white/5 border-white/5 hover:border-white/10",
                        !isRealized && "opacity-50 grayscale contrast-75"
                      )}
                    >
                      <div className="flex justify-between items-start mb-3">
                        <div className="text-[10px] font-mono text-gray-500 group-hover:text-cyan-500 transition-colors uppercase">
                          {cap.id.split('-').slice(0, 3).join('-')}
                        </div>
                        <div className="flex items-center gap-2">
                          {!isRealized && (
                            <span className="text-[8px] font-black bg-white/10 text-gray-400 px-1.5 py-0.5 rounded uppercase tracking-tighter">Planned</span>
                          )}
                          {isRealized && (
                            <span className="text-[8px] font-black bg-emerald-500/20 text-emerald-400 px-1.5 py-0.5 rounded uppercase tracking-tighter">Realized</span>
                          )}
                          <div className="flex items-center gap-1">
                            <span className="text-[10px] font-black text-white/40">CCI</span>
                            <span className={cn(
                              "text-[10px] font-black",
                              cap.cci >= 0.9 ? "text-emerald-400" : cap.cci >= 0.7 ? "text-amber-400" : "text-rose-400"
                            )}>
                              {(cap.cci * 100).toFixed(0)}%
                            </span>
                          </div>
                        </div>
                      </div>
                      <h3 className="text-sm font-black text-white mb-2 group-hover:text-cyan-400 transition-colors leading-tight">
                        {cap.name}
                      </h3>
                      <p className="text-xs text-gray-500 leading-relaxed line-clamp-2">
                        {cap.desc || 'No description available for this capability.'}
                      </p>
                      
                      <div className="absolute top-0 right-0 w-16 h-16 pointer-events-none opacity-10">
                         <span className="absolute top-4 right-4 text-2xl group-hover:scale-125 transition-transform duration-500">
                           {isRealized ? '⚡' : '⏳'}
                         </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      {/* Side Panel: Derivation & Evidence Trace */}
      {selectedCap && (
        <div className="fixed inset-y-0 right-0 w-[450px] bg-[#0a0a0f]/95 backdrop-blur-2xl border-l border-white/10 z-[100] shadow-2xl p-8 flex flex-col animate-in slide-in-from-right duration-500">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-xl font-black text-white tracking-tighter">Axiom Trace</h2>
            <button 
              onClick={() => setSelectedCap(null)}
              className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-rose-500/20 hover:text-rose-500 transition-all"
            >
              ✕
            </button>
          </div>

          <div className="flex-1 space-y-8 overflow-y-auto pr-4 custom-scrollbar">
            <section>
              <div className="flex items-center justify-between mb-2">
                <label className="text-[10px] font-black text-cyan-500 uppercase tracking-widest block">Capability</label>
                <span className={cn(
                  "text-[10px] font-black px-2 py-0.5 rounded uppercase border",
                  (selectedCap as any).status === 'REALIZED' ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20" : "bg-white/10 text-gray-400 border-white/10"
                )}>
                  {(selectedCap as any).status || 'UNKNOWN'}
                </span>
              </div>
              <div className="text-lg font-bold text-white mb-2">{selectedCap.name}</div>
              <p className="text-sm text-gray-400 leading-relaxed">{selectedCap.desc}</p>
            </section>

            {/* Evidence Section */}
            <section className="p-5 rounded-2xl bg-cyan-500/5 border border-cyan-500/10">
              <label className="text-[10px] font-black text-cyan-500 uppercase tracking-widest block mb-4 flex items-center gap-2">
                <span className="w-1.5 h-1.5 bg-cyan-500 rounded-full animate-pulse shadow-[0_0_8px_#00f5d4]"></span>
                Verifiable Evidence (S2)
              </label>
              
              {evidenceLoading ? (
                <div className="py-4 text-center">
                  <div className="w-4 h-4 border-2 border-cyan-500/20 border-t-cyan-500 rounded-full animate-spin mx-auto mb-2"></div>
                  <p className="text-[10px] text-gray-500 uppercase font-bold">Scanning Repository...</p>
                </div>
              ) : evidence ? (
                <div className="space-y-4">
                  <div className="flex justify-between items-center text-[10px] font-mono text-gray-500 border-b border-white/5 pb-2">
                    <span>Collector: {evidence.collector}</span>
                    <span>{new Date(evidence.collected_at * 1000).toLocaleDateString()}</span>
                  </div>
                  <div className="space-y-3">
                    {evidence.evidence_items?.map((item: any, idx: number) => (
                      <div key={idx} className="space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="text-[11px] font-bold text-gray-300 uppercase">{item.type.replace('_', ' ')}</span>
                          <span className="text-[11px] font-mono text-emerald-400">{(item.value * 100).toFixed(0)}%</span>
                        </div>
                        <p className="text-[10px] text-gray-500 italic leading-tight">{item.detail}</p>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="py-4 text-center border-2 border-dashed border-white/5 rounded-xl">
                  <p className="text-[10px] text-gray-600 uppercase font-black">No Physical Evidence Found</p>
                  <p className="text-[9px] text-gray-700 mt-1">Awaiting automated validation gate.</p>
                </div>
              )}
            </section>

            <div className="space-y-6 relative pl-6">
              <div className="absolute left-[7px] top-2 bottom-2 w-0.5 bg-gradient-to-b from-rose-500 via-cyan-500 to-emerald-500"></div>

              {/* Axiom Node */}
              <section className="relative">
                <div className="absolute -left-[23px] top-1.5 w-3 h-3 rounded-full bg-rose-500 shadow-[0_0_10px_#f43f5e]"></div>
                <label className="text-[10px] font-black text-rose-500 uppercase tracking-widest block mb-1">Layer 0: Axiom</label>
                <div className="p-3 rounded-xl bg-white/5 border border-white/5">
                  <p className="text-xs font-mono text-gray-300 break-all">
                    {selectedCap.derivation?.axiom || 'Inherited from Constitution'}
                  </p>
                </div>
              </section>

              {/* Impl Node */}
              <section className="relative">
                <div className="absolute -left-[23px] top-1.5 w-3 h-3 rounded-full bg-cyan-500 shadow-[0_0_10px_#06b6d4]"></div>
                <label className="text-[10px] font-black text-cyan-500 uppercase tracking-widest block mb-1">Layer 2: Standard/Impl</label>
                <div className="p-3 rounded-xl bg-white/5 border border-white/5">
                  <p className="text-xs font-mono text-gray-300 break-all">
                    {selectedCap.derivation?.impl || 'Generic Interface Standard'}
                  </p>
                </div>
              </section>

              {/* Execution Node */}
              <section className="relative">
                <div className="absolute -left-[23px] top-1.5 w-3 h-3 rounded-full bg-emerald-500 shadow-[0_0_10px_#10b981]"></div>
                <label className="text-[10px] font-black text-emerald-500 uppercase tracking-widest block mb-1">Layer 4: Physical Instance</label>
                <div className="p-3 rounded-xl bg-white/5 border border-white/5">
                  <p className="text-xs text-gray-300 italic mb-2">
                    {(selectedCap as any).status === 'REALIZED' ? 'Validated through real-time telemetry.' : 'Awaiting physical instantiation.'}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] text-gray-500 uppercase font-bold">Confidence Index</span>
                    <span className="text-xs font-mono text-emerald-400">{(selectedCap.cci * 100).toFixed(2)}%</span>
                  </div>
                </div>
              </section>
            </div>
          </div>

          <div className="pt-8 mt-auto border-t border-white/5 text-center">
            <p className="text-[10px] text-gray-600 font-mono">ID: {selectedCap.id}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default CapabilityMap;
