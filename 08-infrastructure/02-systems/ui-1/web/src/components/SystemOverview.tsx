'use client';

import { useEffect, useState } from 'react';
import { cn } from '@/lib/utils';
import { SystemOverview as SystemOverviewType } from '@/lib/api';

interface SystemOverviewProps {
  className?: string;
}

export function SystemOverview({ className }: SystemOverviewProps) {
  const [data, setData] = useState<SystemOverviewType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const response = await fetch('http://localhost:8000/api/system/overview');
        if (!response.ok) throw new Error('Failed to load');
        const result = await response.json();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className={cn('bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6', className)}>
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-[#0a0a0f] rounded w-1/3"></div>
          <div className="grid grid-cols-2 gap-4">
            <div className="h-20 bg-[#0a0a0f] rounded"></div>
            <div className="h-20 bg-[#0a0a0f] rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className={cn('bg-[#1e293b] border border-[rgba(255,0,110,0.2)] rounded-xl p-6', className)}>
        <p className="text-[#ff006e]">{error || '暂无数据'}</p>
      </div>
    );
  }

  const { pillars = [], workers = [], okr = { p0: [], p1: [], p2: [], p3: [] } } = data;

  // Calculate OKR stats
  const p0 = Array.isArray(okr.p0) ? okr.p0 : [];
  const p1 = Array.isArray(okr.p1) ? okr.p1 : [];
  const p2 = Array.isArray(okr.p2) ? okr.p2 : [];
  const p3 = Array.isArray(okr.p3) ? okr.p3 : [];

  const totalTasks = p0.length + p1.length + p2.length + p3.length;
  const completedTasks = p0.filter((t: any) => t.completed).length +
    p1.filter((t: any) => t.completed).length +
    p2.filter((t: any) => t.completed).length +
    p3.filter((t: any) => t.completed).length;
  const completionRate = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

  return (
    <div className={cn('space-y-6', className)}>
      {/* Pillar Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="text-xs text-gray-500 mb-1">系统支柱</div>
          <div className="text-2xl font-bold text-[#00f5d4]">{pillars.length}</div>
        </div>
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="text-xs text-gray-500 mb-1">Workers</div>
          <div className="text-2xl font-bold text-[#00f5d4]">{workers.length}</div>
        </div>
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="text-xs text-gray-500 mb-1">OKR 任务</div>
          <div className="text-2xl font-bold text-[#00f5d4]">{totalTasks}</div>
        </div>
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="text-xs text-gray-500 mb-1">完成率</div>
          <div className="text-2xl font-bold text-[#00f5d4]">{completionRate}%</div>
        </div>
      </div>

      {/* Pillar Progress */}
      <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6">
        <h3 className="text-white font-semibold mb-4">系统支柱成熟度</h3>
        <div className="space-y-3">
          {pillars.slice(0, 6).map((pillar, idx) => (
            <div key={idx} className="flex items-center gap-3">
              <div className="w-24 text-sm text-gray-400 truncate">{pillar.name}</div>
              <div className="flex-1 h-2 bg-[#0a0a0f] rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-[#00f5d4] to-[#00b8a9]"
                  style={{ width: `${pillar.maturity}%` }}
                />
              </div>
              <div className="w-12 text-right text-sm text-[#00f5d4]">{pillar.maturity}%</div>
            </div>
          ))}
        </div>
      </div>

      {/* OKR Status */}
      <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6">
        <h3 className="text-white font-semibold mb-4">OKR 状态</h3>
        <div className="grid grid-cols-4 gap-3">
          {['p0', 'p1', 'p2', 'p3'].map((priority) => {
            const taskArray = priority === 'p0' ? p0 : priority === 'p1' ? p1 : priority === 'p2' ? p2 : p3;
            const completed = taskArray.filter((t: any) => t.completed).length;
            const total = taskArray.length;
            const colors = {
              p0: 'bg-[#ff006e]',
              p1: 'bg-[#ffd60a]',
              p2: 'bg-[#00f5d4]',
              p3: 'bg-[#a0a0a0]',
            };
            const labels = { p0: 'P0 紧急', p1: 'P1 高优', p2: 'P2 中优', p3: 'P3 低优' };
            return (
              <div key={priority} className="p-3 rounded-lg bg-[#0a0a0f] text-center">
                <div className={cn('w-3 h-3 rounded-full mx-auto mb-2', colors[priority as keyof typeof colors])} />
                <div className="text-xs text-gray-500">{labels[priority as keyof typeof labels]}</div>
                <div className="text-lg font-bold text-white">{completed}/{total}</div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Workers Grid */}
      <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6">
        <h3 className="text-white font-semibold mb-4">AI Workers</h3>
        <div className="flex flex-wrap gap-2">
          {workers.slice(0, 12).map((worker) => (
            <div
              key={worker.id}
              className="px-3 py-1.5 rounded-full bg-[#0a0a0f] border border-[rgba(0,245,212,0.3)] text-sm text-[#00f5d4]"
            >
              {worker.name}
            </div>
          ))}
          {workers.length > 12 && (
            <div className="px-3 py-1.5 rounded-full bg-[#0a0a0f] text-sm text-gray-500">
              +{workers.length - 12} more
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default SystemOverview;
