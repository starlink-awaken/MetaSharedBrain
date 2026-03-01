"use client";

import React, { useState } from 'react';
import dynamic from 'next/dynamic';
import { BioBackground } from '@/components/BioBackground';

const GravityGraph = dynamic(() => import('@/components/GravityGraph').then(mod => mod.GravityGraph), {
  ssr: false,
});

const mockData = {
  nodes: [
    { id: 'Prime', name: '@Prime', val: 50, type: 'God' },
    { id: 'Brain', name: 'Brain-Core', val: 30, type: 'System' },
    { id: 'Memory', name: 'Hive-Memory', val: 25, type: 'Memory' },
    { id: 'Worker1', name: '@Worker-01', val: 15, type: 'Agent' },
    { id: 'File1', name: 'SOUL.md', val: 10, type: 'File' },
  ],
  links: [
    { source: 'Prime', target: 'Brain', intensity: 5 },
    { source: 'Brain', target: 'Memory', intensity: 3 },
    { source: 'Brain', target: 'Worker1', intensity: 2 },
    { source: 'Worker1', target: 'File1', intensity: 1 },
  ]
};

export default function Dashboard() {
  const [view, setView] = useState('Default');

  // RFC-016 Phase 4: Filtering logic for Scenario-Based Views
  const filterData = (data: any) => {
    if (view === 'Default') return data;
    
    const filteredNodes = data.nodes.filter((n: any) => {
      if (view === 'Command') return ['system', 'defense', 'agent'].includes(n.type);
      if (view === 'Audit') return ['task', 'system'].includes(n.type);
      if (view === 'Family') return ['agent', 'file'].includes(n.type);
      if (view === 'Evolution') return ['defense', 'file'].includes(n.type);
      return true;
    });

    const nodeIds = new Set(filteredNodes.map((n: any) => n.id));
    const filteredLinks = (data.links || []).filter((l: any) => 
      nodeIds.has(typeof l.source === 'string' ? l.source : l.source.id) && 
      nodeIds.has(typeof l.target === 'string' ? l.target : l.target.id)
    );

    return { nodes: filteredNodes, links: filteredLinks };
  };

  return (
    <main className="relative w-screen h-screen overflow-hidden">
      <BioBackground />
      
      {/* HUD overlay */}
      <div className="absolute top-0 left-0 p-8 z-20 pointer-events-none">
        <h1 className="text-3xl font-bold text-cyan-400 drop-shadow-md">
          GRAVITATIONAL COHERENCE GRAPH
        </h1>
        <p className="text-cyan-700 font-mono mt-2 uppercase tracking-widest">
          Status: ACTIVE | Maturity: BETA | View: {view}
        </p>
      </div>

      {/* Sidebar Controls */}
      <div className="absolute top-1/2 left-8 -translate-y-1/2 z-30 flex flex-col gap-4">
        {['Default', 'Command', 'Audit', 'Family', 'Evolution'].map(v => (
          <button
            key={v}
            onClick={() => setView(v)}
            className={`px-4 py-2 rounded-sm border transition-all pointer-events-auto ${
              view === v 
                ? 'bg-cyan-500/20 border-cyan-400 text-cyan-100 shadow-[0_0_15px_rgba(34,211,238,0.4)]' 
                : 'bg-black/40 border-cyan-900/50 text-cyan-900 hover:border-cyan-700 hover:text-cyan-600'
            } font-mono text-xs uppercase`}
          >
            {v}
          </button>
        ))}
      </div>

      <div className="w-full h-full">
        {/* Pass filter function or wrap logic */}
        <GravityGraph filter={filterData} />
      </div>
    </main>
  );
}
