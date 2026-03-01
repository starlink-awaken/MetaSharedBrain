'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface BusEvent {
  id: string;
  type: string;
  source: string;
  target: string;
  timestamp: string;
  payload: any;
}

export function ContextBusStream() {
  const [events, setEvents] = useState<BusEvent[]>([]);
  const [status, setStatus] = useState<'connected' | 'reconnecting' | 'offline'>('connected');

  useEffect(() => {
    let eventSource: EventSource;

    const connect = () => {
      console.log('🔗 Connecting to Neural Telemetry Stream...');
      eventSource = new EventSource('http://localhost:8000/api/bus/stream');

      eventSource.onopen = () => {
        setStatus('connected');
        console.log('📡 Telemetry Stream ACTIVE.');
      };

      eventSource.onmessage = (event) => {
        try {
          const rawData = JSON.parse(event.data);
          const newEvent: BusEvent = {
            id: rawData.id || `EVT-${Date.now()}`,
            type: rawData.type || 'UNKNOWN',
            source: rawData.source || 'SYSTEM',
            target: rawData.target || 'BROADCAST',
            timestamp: rawData.timestamp || new Date().toISOString(),
            payload: rawData.payload || {}
          };

          setEvents((prev) => [newEvent, ...prev].slice(0, 50));
        } catch (err) {
          console.error('Failed to parse telemetry event:', err);
        }
      };

      eventSource.onerror = (err) => {
        console.warn('Telemetry Stream interrupted. Retrying...', err);
        setStatus('reconnecting');
        eventSource.close();
        // Retry logic handled by EventSource naturally, but we force refresh status
        setTimeout(connect, 5000);
      };
    };

    connect();

    return () => {
      if (eventSource) eventSource.close();
    };
  }, []);

  return (
    <Card className="neural-card border-0 h-full flex flex-col">
      <CardHeader className="border-b border-white/5 py-4 flex flex-row items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center">
            <span className={cn("text-cyan-500", status === 'connected' && "animate-pulse")}>📡</span>
          </div>
          <div>
            <CardTitle className="text-sm font-black text-white uppercase tracking-tighter">Context Bus (Live Telemetry)</CardTitle>
            <div className="flex items-center gap-1.5">
              <div className={cn(
                "w-1.5 h-1.5 rounded-full shadow-[0_0_5px_currentColor]",
                status === 'connected' ? "bg-emerald-500 text-emerald-500" : "bg-rose-500 text-rose-500"
              )}></div>
              <span className="text-[9px] text-gray-500 font-bold uppercase tracking-widest">{status}</span>
            </div>
          </div>
        </div>
        <div className="text-right">
          <p className="text-[10px] text-gray-600 font-mono uppercase">Streaming</p>
          <p className="text-xs font-mono text-cyan-400">Real-time</p>
        </div>
      </CardHeader>
      
      <CardContent className="p-0 flex-1 overflow-hidden relative min-h-[300px]">
        <div className="absolute inset-0 overflow-y-auto custom-scrollbar p-4 space-y-3">
          {events.map((ev) => (
            <div key={ev.id} className="group p-3 rounded-xl bg-white/[0.02] border border-white/5 hover:border-cyan-500/20 transition-all duration-300 animate-in fade-in slide-in-from-left-2">
              <div className="flex items-center justify-between mb-2">
                <span className="text-[9px] font-black text-cyan-500/80 uppercase tracking-tighter px-1.5 py-0.5 rounded bg-cyan-500/5 border border-cyan-500/10">
                  {ev.type}
                </span>
                <span className="text-[9px] text-gray-600 font-mono">
                  {new Date(ev.timestamp).toLocaleTimeString()}
                </span>
              </div>
              <div className="flex items-center gap-2 text-[11px] font-mono text-gray-300 truncate">
                <span className="text-emerald-400">{ev.source}</span>
                <span className="text-gray-600">→</span>
                <span className="text-purple-400">{ev.target.split('/').pop()}</span>
              </div>
              <div className="mt-2 h-0.5 w-full bg-white/5 rounded-full overflow-hidden">
                <div className="h-full bg-cyan-500/50 animate-pulse" style={{ width: '100%' }}></div>
              </div>
            </div>
          ))}
          {events.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center opacity-20 py-20">
              <span className="text-4xl mb-2 animate-bounce">🧊</span>
              <p className="text-[10px] font-black uppercase tracking-widest">Listening for Neural Traffic...</p>
            </div>
          )}
        </div>
        
        {/* Decorative Grid Overlay */}
        <div className="absolute inset-0 pointer-events-none bg-[radial-gradient(circle_at_50%_-20%,rgba(0,245,212,0.05),transparent_70%)]"></div>
      </CardContent>
    </Card>
  );
}
