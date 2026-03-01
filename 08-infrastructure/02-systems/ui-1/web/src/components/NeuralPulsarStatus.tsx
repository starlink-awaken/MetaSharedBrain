'use client';

import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface PulsarData {
  status: string;
  pulse_events: number;
  last_pulse_timestamp: number;
}

interface NeuralPulsarStatusProps {
  data: PulsarData;
}

export function NeuralPulsarStatus({ data }: NeuralPulsarStatusProps) {
  const lastPulse = data.last_pulse_timestamp ? new Date(data.last_pulse_timestamp * 1000) : null;
  const pulseCount = data.pulse_events || 0;
  
  // Stages from spec
  const stages = [
    { id: 'sense', name: 'Sense', color: 'bg-cyan-500' },
    { id: 'align', name: 'Align', color: 'bg-blue-500' },
    { id: 'act', name: 'Act', color: 'bg-purple-500' },
    { id: 'eval', name: 'Eval', color: 'bg-pink-500' },
    { id: 'evolve', name: 'Evolve', color: 'bg-emerald-500' }
  ];

  return (
    <Card className="neural-card border-0 overflow-hidden relative">
      <CardContent className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-gray-400 text-[10px] uppercase tracking-widest font-bold">Autonomic Nervous System</h3>
            <p className="text-lg font-black text-white">Neural Pulsar v1.0</p>
          </div>
          <div className="text-right">
            <span className="text-cyan-400 font-mono text-xl leading-none">#{pulseCount}</span>
            <p className="text-[10px] text-gray-500 uppercase">Pulse Index</p>
          </div>
        </div>

        {/* Pulse Visualizer */}
        <div className="flex items-center gap-2 mb-6 h-12">
          {stages.map((stage, idx) => (
            <div key={stage.id} className="flex-1 flex flex-col items-center gap-2">
              <div className={cn(
                "w-full h-1 rounded-full bg-white/5 relative overflow-hidden",
                idx === 0 ? "neon-border" : ""
              )}>
                {idx === 0 && <div className="absolute inset-0 bg-cyan-500 animate-pulse"></div>}
              </div>
              <span className={cn(
                "text-[9px] uppercase tracking-tighter",
                idx === 0 ? "text-cyan-400 font-bold" : "text-gray-600"
              )}>{stage.name}</span>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white/5 rounded-lg p-3 border border-white/5">
            <p className="text-[9px] text-gray-500 uppercase mb-1">Last Activity</p>
            <p className="text-xs font-mono text-gray-300">
              {lastPulse ? lastPulse.toLocaleTimeString() : 'N/A'}
            </p>
          </div>
          <div className="bg-white/5 rounded-lg p-3 border border-white/5">
            <p className="text-[9px] text-gray-500 uppercase mb-1">Duty Cycle</p>
            <p className="text-xs font-mono text-gray-300">300s (Stable)</p>
          </div>
        </div>
      </CardContent>
      
      {/* Heartbeat Line Animation Placeholder */}
      <div className="absolute bottom-0 left-0 w-full h-1 opacity-20">
        <div className="w-full h-full bg-cyan-500/20 blur-sm"></div>
      </div>
    </Card>
  );
}
