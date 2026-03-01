'use client';

import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { User, Shield, Clock } from 'lucide-react';

interface PossessionInfo {
  agent: string;
  circle: string;
  active_since: string | null;
}

export default function PossessionStatus() {
  const [data, setData] = useState<PossessionInfo | null>(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await fetch('http://localhost:8000/api/system/possession');
        const json = await res.json();
        setData(json);
      } catch (e) {
        console.error('Failed to fetch possession status', e);
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  if (!data) return null;

  return (
    <Card className="bg-slate-900/50 border-cyan-500/30 backdrop-blur-md">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-cyan-400 flex items-center gap-2">
          <User className="w-4 h-4" />
          CURRENT POSSESSION
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <span className="text-2xl font-bold text-white tracking-tight">
              {data.agent}
            </span>
            <div className="px-2 py-1 rounded bg-purple-500/20 border border-purple-500/50 flex items-center gap-1">
              <Shield className="w-3 h-3 text-purple-400" />
              <span className="text-xs font-mono text-purple-300">Circle-{data.circle}</span>
            </div>
          </div>
          
          <div className="flex items-center gap-2 text-slate-400">
            <Clock className="w-3 h-3" />
            <span className="text-xs">
              Active since: {data.active_since ? new Date(data.active_since).toLocaleTimeString() : 'Establishing...'}
            </span>
          </div>

          <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div 
              className="bg-cyan-500 h-full animate-pulse shadow-[0_0_8px_rgba(6,182,212,0.5)]" 
              style={{ width: '100%' }}
            />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
