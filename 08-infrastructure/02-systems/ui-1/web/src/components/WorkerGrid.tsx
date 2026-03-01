'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface Worker {
  id: string;
  name: string;
  load: number;
  status: string;
}

interface WorkerGridProps {
  workers: Worker[];
  loads: Record<string, number>;
}

export function WorkerGrid({ workers, loads }: WorkerGridProps) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {workers.map((worker) => {
        const workerIdShort = worker.id.replace('worker-', '').toLowerCase();
        const loadCount = loads[workerIdShort] || 0;
        const loadPercent = Math.min(100, (loadCount / 5) * 100); // Assume 5 is high load
        
        return (
          <Card key={worker.id} className="neural-card border-0 overflow-hidden group">
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between">
                <CardTitle className="text-sm font-bold text-gray-300 group-hover:text-cyan-400 transition-colors">
                  @{worker.name}
                </CardTitle>
                <div className={cn(
                  "w-2 h-2 rounded-full",
                  loadCount === 0 ? "bg-emerald-500 shadow-[0_0_8px_#10b981]" : "bg-amber-500 shadow-[0_0_8px_#f59e0b]"
                )} />
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between mb-2">
                <span className="text-[10px] uppercase tracking-widest text-gray-500">Cognitive Load</span>
                <span className="text-xs font-mono text-gray-400">{loadCount} tasks</span>
              </div>
              <div className="w-full bg-white/5 rounded-full h-1.5 overflow-hidden">
                <div 
                  className={cn(
                    "h-full transition-all duration-1000",
                    loadPercent > 70 ? "bg-rose-500" : loadPercent > 30 ? "bg-amber-500" : "bg-cyan-500"
                  )}
                  style={{ width: `${Math.max(5, loadPercent)}%` }}
                />
              </div>
              <div className="mt-4 flex gap-1">
                {['code', 'rfc', 'fix'].map(tag => (
                  <span key={tag} className="text-[8px] px-1.5 py-0.5 rounded border border-white/5 bg-white/5 text-gray-500 uppercase">
                    {tag}
                  </span>
                ))}
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
