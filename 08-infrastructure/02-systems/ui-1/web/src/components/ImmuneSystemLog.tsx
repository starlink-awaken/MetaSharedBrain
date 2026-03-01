'use client';

import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import { Intercept, healSystem } from '@/lib/api';

interface ImmuneSystemLogProps {
  intercepts: (Intercept & { causality_id?: string, intent_id?: string })[];
}

export function ImmuneSystemLog({ intercepts }: ImmuneSystemLogProps) {
  const [healingIds, setHealingIds] = useState<Set<string>>(new Set());
  const [messages, setMessages] = useState<Record<string, { type: 'success' | 'error', text: string }>>({});

  const handleHeal = async (eventId: string) => {
    // ... same as before
  };

  return (
    <Card className="neural-card border-0">
      <CardHeader className="border-b border-white/5 pb-4">
        <div className="flex items-center justify-between">
          <CardTitle className="text-md font-black text-white flex items-center gap-2 tracking-tighter uppercase">
            <svg className="w-5 h-5 text-rose-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.040L3 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622l-.382-3.016z" />
            </svg>
            Immune Intercepts
          </CardTitle>
          <div className="flex items-center gap-2">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-rose-500"></span>
            </span>
            <span className="text-[10px] text-rose-500 uppercase font-black tracking-widest">Active Guard</span>
          </div>
        </div>
      </CardHeader>
      <CardContent className="p-0 max-h-[500px] overflow-y-auto custom-scrollbar">
        <div className="divide-y divide-white/5">
          {intercepts.map((item, idx) => {
            const isHealing = healingIds.has(item.id);
            const msg = messages[item.id];
            
            // Causality logic
            const prevItem = intercepts[idx - 1];
            const nextItem = intercepts[idx + 1];
            const hasCausalityPrev = prevItem && (prevItem.causality_id === item.causality_id || prevItem.intent_id === item.intent_id) && item.causality_id;
            const hasCausalityNext = nextItem && (nextItem.causality_id === item.causality_id || nextItem.intent_id === item.intent_id) && item.causality_id;

            return (
              <div key={item.id} className={cn(
                "p-5 transition-all duration-300 group relative ml-4",
                item.permitted ? "hover:bg-emerald-500/5" : "hover:bg-rose-500/5",
                hasCausalityPrev && "pt-2"
              )}>
                {/* Causality Line */}
                {item.causality_id && (
                  <div className={cn(
                    "absolute -left-4 top-0 bottom-0 w-px bg-white/10 group-hover:bg-cyan-500/30 transition-colors",
                    !hasCausalityPrev && "top-8 rounded-t-full",
                    !hasCausalityNext && "bottom-8 rounded-b-full"
                  )}>
                    {(!hasCausalityPrev || !hasCausalityNext) && (
                      <div className="absolute -left-1.5 top-1/2 -translate-y-1/2 w-3 h-3 rounded-full bg-slate-900 border border-white/20 group-hover:border-cyan-500/50 flex items-center justify-center">
                        <div className="w-1 h-1 rounded-full bg-white/40 group-hover:bg-cyan-400"></div>
                      </div>
                    )}
                  </div>
                )}

                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      <div className={cn(
                        "text-[9px] px-2 py-0.5 rounded font-black uppercase tracking-tighter border",
                        item.permitted 
                          ? "bg-emerald-500/10 text-emerald-500 border-emerald-500/20" 
                          : "bg-rose-500/10 text-rose-500 border-rose-500/20"
                      )}>
                        {item.permitted ? 'Permitted' : 'Blocked'}
                      </div>
                      <span className="text-[10px] font-mono text-gray-500 group-hover:text-gray-300 transition-colors uppercase">
                        {item.payload.actor || 'System'} → {item.payload.operation || item.type}
                      </span>
                    </div>
                    <p className="text-sm text-white font-mono break-all leading-tight mb-2">
                      {item.target || 'System Operation'}
                    </p>
                    
                    {item.payload.reason && !msg && (
                      <p className="text-[11px] text-rose-400/80 italic font-medium leading-snug">
                        ↳ {item.payload.reason}
                      </p>
                    )}

                    {msg && (
                      <p className={cn(
                        "text-[11px] font-black uppercase tracking-widest animate-pulse",
                        msg.type === 'success' ? "text-emerald-400" : "text-rose-500"
                      )}>
                        {msg.text}
                      </p>
                    )}
                  </div>

                  <div className="text-right flex-shrink-0 flex flex-col items-end gap-3">
                    <div className="space-y-0.5">
                      <p className="text-[10px] text-gray-600 font-mono">
                        {new Date(item.timestamp).toLocaleTimeString()}
                      </p>
                      <p className="text-[10px] text-gray-700 font-black uppercase tracking-tighter">
                        Layer {item.payload.target_level ?? item.payload.layer ?? '?'}
                      </p>
                    </div>

                    {/* S3 Healing Button */}
                    {!item.permitted && item.can_heal && !msg && (
                      <button
                        onClick={() => handleHeal(item.id)}
                        disabled={isHealing}
                        className={cn(
                          "px-3 py-1.5 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all",
                          "bg-rose-500 text-white shadow-[0_0_15px_rgba(244,63,94,0.3)] hover:shadow-[0_0_25px_rgba(244,63,94,0.5)]",
                          "disabled:opacity-50 disabled:cursor-not-allowed",
                          isHealing && "animate-pulse"
                        )}
                      >
                        {isHealing ? 'Healing...' : 'Physical Heal'}
                      </button>
                    )}
                  </div>
                </div>
                
                {/* Background Decor */}
                {!item.permitted && (
                  <div className="absolute inset-y-0 left-0 w-0.5 bg-rose-500 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                )}
              </div>
            );
          })}
          {intercepts.length === 0 && (
            <div className="p-12 text-center">
              <div className="text-4xl mb-4 opacity-20">🛡️</div>
              <p className="text-xs text-gray-600 font-black uppercase tracking-[0.2em]">Neural Perimeter Clear</p>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
