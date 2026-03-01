'use client';

import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface HealthScoreCardProps {
  score: number;
  status: 'healthy' | 'degraded' | 'critical';
  title?: string;
  className?: string;
}

export function HealthScoreCard({ score, status, title = '系统健康度', className }: HealthScoreCardProps) {
  const getStatusColor = (s: string) => {
    switch (s) {
      case 'healthy': return '#00f5d4';
      case 'degraded': return '#fee440';
      case 'critical': return '#ff006e';
      default: return '#94a3b8';
    }
  };

  const statusColor = getStatusColor(status);
  const radius = 70;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <Card className={cn('neural-card border-0 overflow-hidden relative group', className)}>
      <div className="scan-line" />
      <CardContent className="p-8 flex flex-col md:flex-row items-center justify-between gap-8">
        <div className="flex-1">
          <h3 className="text-gray-400 text-sm font-medium mb-1 tracking-wider uppercase">{title}</h3>
          <div className="flex items-baseline gap-2">
            <span className="text-6xl font-black tracking-tighter neural-glow-cyan" style={{ color: statusColor }}>
              {Math.round(score)}
            </span>
            <span className="text-gray-500 font-bold text-xl">%</span>
          </div>
          <div className="mt-4 flex items-center gap-3">
            <span className="w-3 h-3 rounded-full animate-pulse" style={{ backgroundColor: statusColor, boxShadow: `0 0 10px ${statusColor}` }}></span>
            <span className="text-sm font-bold uppercase tracking-widest" style={{ color: statusColor }}>
              System {status}
            </span>
          </div>
          <p className="mt-4 text-gray-500 text-sm leading-relaxed max-w-md">
            系统一致性、3PC 同步率及自主心跳状态综合评分。
            {score > 90 ? ' 生物特征稳定，正在持续进化。' : ' 检测到轻微架构漂移，正在执行自愈。'}
          </p>
        </div>

        <div className="relative w-48 h-48 flex items-center justify-center">
          {/* Animated Background Rings */}
          <div className="absolute inset-0 rounded-full border border-cyan-500/10 animate-pulse-ring"></div>
          <div className="absolute inset-4 rounded-full border border-purple-500/10 animate-pulse-ring" style={{ animationDelay: '1s' }}></div>
          
          <svg className="w-full h-full rotate-[-90deg]">
            <circle
              cx="96" cy="96" r={radius}
              stroke="rgba(255,255,255,0.05)"
              strokeWidth="12"
              fill="transparent"
            />
            <circle
              cx="96" cy="96" r={radius}
              stroke={statusColor}
              strokeWidth="12"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              strokeLinecap="round"
              fill="transparent"
              style={{ filter: `drop-shadow(0 0 8px ${statusColor})`, transition: 'stroke-dashoffset 1.5s ease-in-out' }}
            />
          </svg>
          <div className="absolute inset-0 flex items-center justify-center">
             <div className="w-24 h-24 rounded-full flex items-center justify-center bg-cyan-500/5 backdrop-blur-xl border border-white/10 shadow-inner">
                <svg className="w-10 h-10 text-cyan-400 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
             </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

