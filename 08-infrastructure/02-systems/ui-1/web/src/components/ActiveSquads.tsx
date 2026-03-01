'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface Squad {
  id: string;
  name: string;
  objective: string;
  members: string[];
  formed_at: string;
  status: string;
}

export function ActiveSquads() {
  const [squads, setSquads] = useState<Squad[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadSquads() {
      try {
        const res = await fetch('http://localhost:8000/api/squads/active');
        const data = await res.json();
        setSquads(data);
      } catch (err) {
        console.error('Failed to load squads:', err);
      } finally {
        setLoading(false);
      }
    }
    loadSquads();
    const timer = setInterval(loadSquads, 5000);
    return () => clearInterval(timer);
  }, []);

  if (loading) return <div className="animate-pulse h-40 bg-white/5 rounded-2xl"></div>;

  return (
    <Card className="neural-card border-0">
      <CardHeader className="border-b border-white/5 pb-4">
        <CardTitle className="text-md font-black text-white flex items-center gap-2 tracking-tighter uppercase">
          <span className="text-purple-500">👥</span>
          Active Dynamic Squads (Action B)
        </CardTitle>
      </CardHeader>
      <CardContent className="p-4 space-y-4">
        {squads.map((squad) => (
          <div key={squad.id} className="p-4 rounded-xl bg-purple-500/5 border border-purple-500/10 hover:border-purple-500/30 transition-all group">
            <div className="flex justify-between items-start mb-3">
              <div>
                <h4 className="text-sm font-bold text-white group-hover:text-purple-400 transition-colors">{squad.name}</h4>
                <p className="text-[10px] text-gray-500 font-mono mt-0.5">{squad.id}</p>
              </div>
              <span className="text-[9px] bg-emerald-500/10 text-emerald-500 px-2 py-0.5 rounded-full border border-emerald-500/20 font-black uppercase">
                {squad.status}
              </span>
            </div>
            
            <p className="text-xs text-gray-300 mb-4 line-clamp-2 italic">“{squad.objective}”</p>
            
            <div className="flex flex-wrap gap-2">
              {squad.members.map((member) => (
                <div key={member} className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-white/5 border border-white/5 text-[10px] font-bold text-gray-400">
                  <div className="w-1.5 h-1.5 rounded-full bg-purple-500 shadow-[0_0_5px_#9b5de5]"></div>
                  {member.replace('@worker-', '').toUpperCase()}
                </div>
              ))}
            </div>
            
            <div className="mt-4 pt-3 border-t border-white/5 flex justify-between items-center text-[9px] text-gray-600 uppercase font-bold">
              <span>Formed: {new Date(squad.formed_at).toLocaleTimeString()}</span>
              <span>CCI Optimized Match</span>
            </div>
          </div>
        ))}
        
        {squads.length === 0 && (
          <div className="py-8 text-center">
            <p className="text-xs text-gray-600 font-black uppercase tracking-widest">No Active Squads</p>
            <p className="text-[10px] text-gray-700 mt-1 uppercase">Awaiting Intent Trigger</p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
