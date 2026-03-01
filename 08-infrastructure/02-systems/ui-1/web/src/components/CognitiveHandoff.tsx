'use client';

import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { Brain, ArrowRightLeft, History } from 'lucide-react';

interface MindSnapshot {
  task_id: string;
  timestamp: string;
  actor: string;
  summary: string;
}

export default function CognitiveHandoff() {
  const [snapshots, setSnapshots] = useState<MindSnapshot[]>([]);

  useEffect(() => {
    const fetchSnapshots = async () => {
      try {
        const res = await fetch('http://localhost:8000/api/system/mind-snapshots');
        const json = await res.json();
        setSnapshots(json);
      } catch (e) {
        console.error('Failed to fetch mind snapshots', e);
      }
    };

    fetchSnapshots();
    const interval = setInterval(fetchSnapshots, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <Card className="bg-slate-900/50 border-purple-500/30 backdrop-blur-md">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-purple-400 flex items-center gap-2">
          <ArrowRightLeft className="w-4 h-4" />
          COGNITIVE HANDOFFS
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3 max-h-[300px] overflow-y-auto pr-2 custom-scrollbar">
          {snapshots.length === 0 ? (
            <div className="text-xs text-slate-500 italic py-4 text-center">
              No active logic snapshots detected.
            </div>
          ) : (
            snapshots.map((s, i) => (
              <div key={i} className="p-2 rounded bg-slate-800/50 border border-slate-700/50 hover:border-purple-500/50 transition-colors">
                <div className="flex justify-between items-start mb-1">
                  <span className="text-xs font-bold text-white flex items-center gap-1">
                    <Brain className="w-3 h-3 text-purple-400" />
                    {s.task_id.toUpperCase()}
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">
                    {new Date(s.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <div className="text-[10px] text-slate-400 line-clamp-2 italic mb-1">
                  "{s.summary}"
                </div>
                <div className="flex items-center gap-1">
                  <span className="text-[10px] text-purple-300/70">Source:</span>
                  <span className="text-[10px] text-purple-300 font-mono">{s.actor}</span>
                </div>
              </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  );
}
