'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ComponentStatus } from '@/lib/api';
import { cn } from '@/lib/utils';

interface ComponentCardProps {
  name: string;
  status: ComponentStatus;
  className?: string;
}

export function ComponentCard({ name, status, className }: ComponentCardProps) {
  const isHealthy = status.status === 'healthy' || status.status === 'active' || status.status === 'compliant';
  const isWarning = status.status === 'warning' || status.status === 'degraded';

  return (
    <Card className={cn('neural-card border-0 group relative overflow-hidden', className)}>
      <CardHeader className="pb-2 relative z-10">
        <div className="flex items-center justify-between">
          <CardTitle className="text-[10px] uppercase tracking-[0.2em] text-gray-500 font-bold group-hover:text-cyan-400 transition-colors">
            {name}
          </CardTitle>
          <div className={cn(
            "w-1.5 h-1.5 rounded-full",
            isHealthy ? "bg-cyan-500 shadow-[0_0_8px_#00f5d4]" : isWarning ? "bg-amber-500 shadow-[0_0_8px_#fee440]" : "bg-rose-500 shadow-[0_0_8px_#ff006e]"
          )} />
        </div>
      </CardHeader>
      <CardContent className="relative z-10">
        <div className="flex items-baseline justify-between">
          <span className="text-xl font-black text-gray-200 capitalize tracking-tight">
            {status.status}
          </span>
          {status.sync_rate !== undefined && (
            <span className="text-[10px] font-mono text-cyan-500/70">
              {status.sync_rate.toFixed(1)}%
            </span>
          )}
        </div>
        
        {status.total_events !== undefined && (
          <div className="grid grid-cols-2 gap-2 mt-4">
            <div className="bg-white/5 p-2 rounded border border-white/5">
              <p className="text-[8px] uppercase text-gray-500">Events</p>
              <p className="text-xs font-bold text-gray-300">{status.total_events.toLocaleString()}</p>
            </div>
            <div className="bg-white/5 p-2 rounded border border-white/5">
              <p className="text-[8px] uppercase text-gray-500">Pending</p>
              <p className="text-xs font-bold text-amber-500">{status.pending?.toLocaleString() || 0}</p>
            </div>
          </div>
        )}

        {status.reason && (
          <p className="mt-3 text-[9px] text-gray-500 italic truncate" title={status.reason}>
            {status.reason}
          </p>
        )}
        
        <div className="mt-4 w-full h-[2px] bg-white/5 rounded-full overflow-hidden">
          <div 
            className={cn(
              "h-full transition-all duration-1000",
              isHealthy ? "bg-cyan-500" : isWarning ? "bg-amber-500" : "bg-rose-500"
            )}
            style={{ width: isHealthy ? '100%' : isWarning ? '60%' : '30%' }}
          />
        </div>
      </CardContent>
      <div className="absolute -bottom-2 -right-2 w-12 h-12 bg-white/5 rounded-full blur-xl group-hover:bg-cyan-500/10 transition-colors"></div>
    </Card>
  );
}

