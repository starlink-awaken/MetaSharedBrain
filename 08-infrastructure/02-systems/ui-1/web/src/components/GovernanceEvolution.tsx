'use client';

import React from 'react';

interface Rule {
  gene_id: string;
  fragment_key: string;
  content: string;
  priority: number;
}

interface GovernanceEvolutionProps {
  rules: Rule[];
}

export const GovernanceEvolution: React.FC<GovernanceEvolutionProps> = ({ rules }) => {
  if (!rules || rules.length === 0) {
    return (
      <div className="neural-card p-6 rounded-2xl h-full flex flex-center items-center justify-center text-gray-500 italic text-sm">
        No evolved governance patterns detected yet.
      </div>
    );
  }

  return (
    <div className="neural-card p-6 rounded-2xl h-full">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-sm font-bold uppercase tracking-widest text-cyan-400">Evolved Governance Patterns</h3>
        <span className="bg-cyan-500/10 text-cyan-400 text-[10px] px-2 py-1 rounded-full font-mono">
          {rules.length} NEW RULES
        </span>
      </div>

      <div className="space-y-4">
        {rules.map((rule, idx) => (
          <div key={idx} className="bg-white/5 border border-white/5 rounded-xl p-4 hover:border-cyan-500/30 transition-all group">
            <div className="flex justify-between items-start mb-2">
              <span className="text-[10px] font-mono text-purple-400 uppercase">{rule.fragment_key}</span>
              <span className="text-[10px] bg-purple-500/20 text-purple-300 px-1.5 rounded">P{rule.priority}</span>
            </div>
            <p className="text-xs text-gray-300 leading-relaxed font-mono italic">
              {rule.content}
            </p>
            <div className="mt-3 flex items-center gap-2">
              <div className="h-1 flex-1 bg-gray-800 rounded-full overflow-hidden">
                <div className="h-full bg-cyan-500 w-full animate-pulse"></div>
              </div>
              <span className="text-[9px] text-cyan-500 font-bold uppercase">Active Shield</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
