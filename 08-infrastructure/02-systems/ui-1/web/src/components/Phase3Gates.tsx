'use client';

import { useEffect, useState } from 'react';
import { cn } from '@/lib/utils';

// 门禁等级定义
export type GateLevel = 'G0' | 'G1' | 'G2' | 'G3';

// 门禁状态
export type GateStatus = 'passed' | 'in_progress' | 'pending' | 'failed';

// 门禁数据结构
export interface GateData {
  level: GateLevel;
  name: string;
  description: string;
  status: GateStatus;
  total_checks: number;
  passed_checks: number;
  progress: number; // 0-100
}

// API 返回的原始数据结构
export interface Phase3GatesResponse {
  gates: {
    G0: GateData;
    G1: GateData;
    G2: GateData;
    G3: GateData;
  };
  last_updated: string;
}

// 门禁名称映射（中文）
const GATE_NAMES: Record<GateLevel, { name: string; description: string }> = {
  G0: { name: '宪法对齐', description: 'Constitutional Alignment' },
  G1: { name: '契约检查', description: 'Contract Validation' },
  G2: { name: '运行时就绪', description: 'Runtime Readiness' },
  G3: { name: '跨层就绪', description: 'Cross-Layer Readiness' },
};

// 状态图标映射
const STATUS_ICONS: Record<GateStatus, string> = {
  passed: '✅',
  in_progress: '🔄',
  pending: '⏳',
  failed: '❌',
};

// 状态颜色映射
const STATUS_COLORS: Record<GateStatus, string> = {
  passed: 'text-[#00f5d4]',
  in_progress: 'text-[#ffd60a]',
  pending: 'text-[#a0a0a0]',
  failed: 'text-[#ff006e]',
};

// 状态背景色映射
const STATUS_BG_COLORS: Record<GateStatus, string> = {
  passed: 'bg-[#00f5d4]',
  in_progress: 'bg-[#ffd60a]',
  pending: 'bg-[#a0a0a0]',
  failed: 'bg-[#ff006e]',
};

// 获取门禁数据的函数
async function fetchPhase3Gates(): Promise<Phase3GatesResponse> {
  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const response = await fetch(`${API_BASE_URL}/api/phase3/gates`);
  if (!response.ok) {
    throw new Error(`Phase3 Gates API error: ${response.statusText}`);
  }
  return response.json();
}

// 单个门禁卡片组件
interface GateCardProps {
  gate: GateData;
}

function GateCard({ gate }: GateCardProps) {
  const passRate = gate.total_checks > 0
    ? Math.round((gate.passed_checks / gate.total_checks) * 100)
    : 0;

  return (
    <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6 transition-all duration-300 hover:border-[rgba(0,245,212,0.4)] hover:shadow-[0_0_20px_rgba(0,245,212,0.1)]">
      {/* 标题和状态 */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-[#0a0a0f] border border-[rgba(0,245,212,0.3)]">
            <span className="text-sm font-bold text-[#00f5d4]">{gate.level}</span>
          </div>
          <div>
            <h3 className="text-white font-semibold">{gate.name}</h3>
            <p className="text-xs text-gray-500">{gate.description}</p>
          </div>
        </div>
        <div className={cn('text-2xl', STATUS_COLORS[gate.status])}>
          {STATUS_ICONS[gate.status]}
        </div>
      </div>

      {/* 进度条 */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-gray-400">进度</span>
          <span className="text-xs font-medium" style={{ color: STATUS_COLORS[gate.status].replace('text-', '') }}>
            {gate.progress}%
          </span>
        </div>
        <div className="h-2 bg-[#0a0a0f] rounded-full overflow-hidden">
          <div
            className={cn('h-full transition-all duration-500', STATUS_BG_COLORS[gate.status])}
            style={{
              width: `${gate.progress}%`,
              background: gate.status === 'passed'
                ? 'linear-gradient(90deg, #00f5d4 0%, #00b8a9 100%)'
                : gate.status === 'in_progress'
                ? 'linear-gradient(90deg, #ffd60a 0%, #ff9500 100%)'
                : gate.status === 'failed'
                ? 'linear-gradient(90deg, #ff006e 0%, #ff4d6a 100%)'
                : 'linear-gradient(90deg, #a0a0a0 0%, #6b6b6b 100%)',
            }}
          />
        </div>
      </div>

      {/* 检查项统计 */}
      <div className="grid grid-cols-2 gap-4">
        <div className="text-center p-3 rounded-lg bg-[#0a0a0f]">
          <div className="text-lg font-bold text-white">{gate.total_checks}</div>
          <div className="text-xs text-gray-500">总检查项</div>
        </div>
        <div className="text-center p-3 rounded-lg bg-[#0a0a0f]">
          <div className={cn('text-lg font-bold', STATUS_COLORS[gate.status])}>
            {passRate}%
          </div>
          <div className="text-xs text-gray-500">通过率</div>
        </div>
      </div>
    </div>
  );
}

// 加载状态组件
function LoadingState() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {[1, 2, 3, 4].map((i) => (
        <div
          key={i}
          className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6 animate-pulse"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-lg bg-[#0a0a0f]" />
            <div className="space-y-2">
              <div className="h-4 w-20 bg-[#0a0a0f] rounded" />
              <div className="h-3 w-16 bg-[#0a0a0f] rounded" />
            </div>
          </div>
          <div className="h-2 bg-[#0a0a0f] rounded-full mb-4" />
          <div className="grid grid-cols-2 gap-4">
            <div className="h-14 bg-[#0a0a0f] rounded-lg" />
            <div className="h-14 bg-[#0a0a0f] rounded-lg" />
          </div>
        </div>
      ))}
    </div>
  );
}

// 错误状态组件
function ErrorState({ message }: { message: string }) {
  return (
    <div className="bg-[#1e293b] border border-[rgba(255,0,110,0.3)] rounded-xl p-6">
      <div className="flex items-center justify-center gap-3">
        <span className="text-2xl">⚠️</span>
        <div>
          <p className="text-[#ff006e] font-medium">加载失败</p>
          <p className="text-xs text-gray-500 mt-1">{message}</p>
        </div>
      </div>
    </div>
  );
}

// 主组件
interface Phase3GatesProps {
  className?: string;
}

export function Phase3Gates({ className }: Phase3GatesProps) {
  const [gates, setGates] = useState<GateData[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadGates() {
      try {
        const data = await fetchPhase3Gates();
        // Transform API response to component format
        const gateKeys = ['G0', 'G1', 'G2', 'G3'] as const;
        const transformed = gateKeys.map((key) => {
          const g = (data.gates as any)[key];
          return {
            level: key,
            name: g.name || key,
            description: g.name || '',
            status: g.pass_rate >= 80 ? 'passed' : g.pass_rate > 0 ? 'in_progress' : 'pending' as GateStatus,
            total_checks: g.total_instances || 0,
            passed_checks: g.passed || 0,
            progress: g.pass_rate || 0,
          };
        });
        setGates(transformed);
      } catch (err) {
        setError(err instanceof Error ? err.message : '未知错误');
      } finally {
        setLoading(false);
      }
    }
    loadGates();
  }, []);

  if (loading) {
    return (
      <div className={className}>
        <LoadingState />
      </div>
    );
  }

  if (error) {
    return (
      <div className={className}>
        <ErrorState message={error} />
      </div>
    );
  }

  return (
    <div className={cn('grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4', className)}>
      {gates?.map((gate) => (
        <GateCard key={gate.level} gate={gate} />
      ))}
    </div>
  );
}

export default Phase3Gates;
